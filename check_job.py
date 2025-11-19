#!/usr/bin/env python3
"""
Check RunPod job status
"""

import requests
import json
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

SERVERLESS_API_ID = os.getenv('SERVERLESS_API_ID')
API_KEY = os.getenv('API_KEY')

def check_job_status(job_id):
    """Check the status of a RunPod job"""
    
    status_url = f"https://api.runpod.ai/v2/{SERVERLESS_API_ID}/status/{job_id}"
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    
    try:
        print(f"Checking job status: {job_id}")
        response = requests.get(status_url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            status = result.get('status')
            
            print(f"Job Status: {status}")
            print(f"Execution Time: {result.get('executionTime', 'N/A')}ms")
            print(f"Job ID: {result.get('id')}")
            
            if status == 'COMPLETED':
                print("Video generation completed!")
                output_data = result.get('output')
                if output_data:
                    print("Output data available")
                    if isinstance(output_data, dict):
                        print(f"Output keys: {list(output_data.keys())}")
                    else:
                        print(f"Output type: {type(output_data)}")
                else:
                    print("No output data found")
            elif status == 'IN_PROGRESS':
                print("Video generation in progress...")
            elif status == 'IN_QUEUE':
                print("Video generation queued...")
            elif status == 'FAILED':
                print("Video generation failed")
                print(f"Error: {result.get('error', 'Unknown error')}")
            else:
                print(f"Full response: {json.dumps(result, indent=2)}")
                
            return result
        else:
            print(f"Error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    # Check the new job
    job_id = "eb0f17ce-e1b0-495a-bcb8-693a84efdfef-e2"
    result = check_job_status(job_id)
    
    if result and result.get('status') == 'COMPLETED':
        print("\nYour video is ready! You can now use the UI to fetch it.")
        print("1. Go to http://localhost:5000")
        print("2. Enter the job ID in the manual check field")
        print("3. Click 'Check' to fetch your video")
