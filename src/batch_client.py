"""
Batch API client for OpenAI - enables faster processing of multiple requests
Uses OpenAI's Batch API for asynchronous batch processing
"""

import os
import json
import time
from typing import List, Dict, Any, Optional
from pathlib import Path
from openai import OpenAI
from datetime import datetime


class BatchAPIClient:
    def __init__(self, api_key: Optional[str] = None):
        """Initialize OpenAI Batch API client."""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.api_key)
    
    def create_batch_requests(self, 
                            messages_list: List[List[Dict[str, str]]], 
                            model: str = "gpt-4o-mini",
                            max_tokens: int = 4096,
                            json_mode: bool = False) -> List[Dict[str, Any]]:
        """
        Convert a list of message lists into batch API request format.
        
        Args:
            messages_list: List of message lists (each message list is a conversation)
            model: Model to use
            max_tokens: Max tokens per request
            json_mode: Whether to use JSON response format
            
        Returns:
            List of batch request dicts in JSONL format ready for submission
        """
        requests = []
        
        for idx, messages in enumerate(messages_list):
            request = {
                "custom_id": f"request-{idx}",
                "method": "POST",
                "url": "/v1/chat/completions",
                "body": {
                    "model": model,
                    "messages": messages,
                    "max_completion_tokens": max_tokens,
                }
            }
            
            if json_mode:
                request["body"]["response_format"] = {"type": "json_object"}
            
            requests.append(request)
        
        return requests
    
    def submit_batch(self, requests: List[Dict[str, Any]]) -> str:
        """
        Submit a batch of requests to OpenAI.
        
        Args:
            requests: List of batch requests
            
        Returns:
            Batch ID for tracking
        """
        # Create a temporary JSONL file
        temp_file = f"/tmp/batch_requests_{datetime.now().timestamp()}.jsonl"
        
        with open(temp_file, 'w') as f:
            for request in requests:
                f.write(json.dumps(request) + '\n')
        
        # Upload batch file
        with open(temp_file, 'rb') as f:
            batch_file = self.client.beta.files.upload(
                file=(temp_file, f, 'application/jsonl'),
            )
        
        # Create batch
        batch = self.client.beta.batches.create(
            input_file_id=batch_file.id,
            endpoint="/v1/chat/completions",
            timeout_minutes=24 * 60,  # 24 hours
        )
        
        # Clean up temp file
        os.remove(temp_file)
        
        return batch.id
    
    def get_batch_status(self, batch_id: str) -> Dict[str, Any]:
        """Get the status of a batch."""
        batch = self.client.beta.batches.retrieve(batch_id)
        return {
            "id": batch.id,
            "status": batch.status,
            "input_file_id": batch.input_file_id,
            "output_file_id": batch.output_file_id,
            "error_file_id": batch.errors.data[0].id if batch.errors else None,
            "request_counts": {
                "total": batch.request_counts.total,
                "completed": batch.request_counts.completed,
                "failed": batch.request_counts.failed,
                "processing": batch.request_counts.processing,
            }
        }
    
    def wait_for_batch(self, batch_id: str, check_interval: int = 30, max_wait: int = 86400) -> str:
        """
        Wait for a batch to complete.
        
        Args:
            batch_id: Batch ID to monitor
            check_interval: Seconds between status checks
            max_wait: Maximum seconds to wait
            
        Returns:
            Output file ID when complete
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            status = self.get_batch_status(batch_id)
            print(f"Batch {batch_id}: {status['status']} "
                  f"({status['request_counts']['completed']}/{status['request_counts']['total']} completed)")
            
            if status['status'] == 'completed':
                return status['output_file_id']
            elif status['status'] in ['failed', 'expired']:
                raise RuntimeError(f"Batch {batch_id} failed with status: {status['status']}")
            
            time.sleep(check_interval)
        
        raise TimeoutError(f"Batch {batch_id} did not complete within {max_wait} seconds")
    
    def retrieve_batch_results(self, output_file_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve results from a completed batch.
        
        Args:
            output_file_id: Output file ID from completed batch
            
        Returns:
            List of results with format: {"custom_id": str, "result": {"message": {"content": str}}}
        """
        results = []
        
        # Download and parse the output file
        file_content = self.client.beta.files.content(output_file_id).text
        
        for line in file_content.strip().split('\n'):
            if line:
                results.append(json.loads(line))
        
        return results
    
    def process_batch_sync(self, 
                          messages_list: List[List[Dict[str, str]]],
                          model: str = "gpt-4o-mini",
                          max_tokens: int = 4096,
                          json_mode: bool = False,
                          check_interval: int = 30,
                          max_wait: int = 86400) -> List[str]:
        """
        Process a batch of requests synchronously (submit and wait for completion).
        
        Args:
            messages_list: List of message lists
            model: Model to use
            max_tokens: Max tokens per request
            json_mode: Whether to use JSON response format
            check_interval: Seconds between status checks
            max_wait: Maximum seconds to wait
            
        Returns:
            List of response content strings, indexed same as messages_list
        """
        print(f"Creating batch with {len(messages_list)} requests...")
        requests = self.create_batch_requests(messages_list, model, max_tokens, json_mode)
        
        print("Submitting batch to OpenAI...")
        batch_id = self.submit_batch(requests)
        print(f"Batch submitted with ID: {batch_id}")
        
        print("Waiting for batch to complete...")
        output_file_id = self.wait_for_batch(batch_id, check_interval, max_wait)
        
        print("Retrieving results...")
        batch_results = self.retrieve_batch_results(output_file_id)
        
        # Map results back by custom_id
        results_by_id = {}
        for result in batch_results:
            custom_id = result['custom_id']
            if result['result'].get('error'):
                results_by_id[custom_id] = None  # Error case
            else:
                content = result['result']['message']['content']
                results_by_id[custom_id] = content
        
        # Return in original order
        responses = []
        for idx in range(len(messages_list)):
            responses.append(results_by_id.get(f"request-{idx}"))
        
        return responses
