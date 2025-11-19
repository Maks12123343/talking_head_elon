#!/usr/bin/env python3
"""
Fetch a completed video from RunPod using job ID
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SERVERLESS_API_ID = os.getenv('SERVERLESS_API_ID')
API_KEY = os.getenv('API_KEY')

def fetch_completed_video(job_id):
    """Fetch a completed video from RunPod"""
    
    if not all([SERVERLESS_API_ID, API_KEY]):
        print("❌ Missing environment variables. Please check your .env file.")
        return False
    
    # Check job status
    status_url = f"https://api.runpod.ai/v2/{SERVERLESS_API_ID}/status/{job_id}"
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    
    try:
        print(f"🔍 Checking job status: {job_id}")
        response = requests.get(status_url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            status = result.get('status')
            
            print(f"📊 Job status: {status}")
            
            if status == 'COMPLETED':
                output_data = result.get('output')
                if output_data:
                    print("✅ Video generation completed!")
                    
                    # Try to find video data
                    video_data = None
                    
                    # Check if output is directly a base64 string
                    if isinstance(output_data, str):
                        video_data = output_data
                    # Check if output has an 'images' array (for animated webp)
                    elif isinstance(output_data, dict) and 'images' in output_data:
                        images = output_data['images']
                        if images and len(images) > 0:
                            video_data = images[0]
                    # Check if output is a dict with base64 data
                    elif isinstance(output_data, dict):
                        # Sometimes the video might be in a different key
                        for key, value in output_data.items():
                            if isinstance(value, str) and len(value) > 1000:  # Likely base64 video
                                video_data = value
                                break
                    
                    if video_data and isinstance(video_data, str):
                        # Save the base64 data to a file
                        base64_filename = f"video_{job_id}_base64.txt"
                        with open(base64_filename, 'w') as f:
                            f.write(video_data)
                        
                        print(f"💾 Base64 data saved to: {base64_filename}")
                        print(f"📏 Base64 data length: {len(video_data)} characters")
                        
                        # Convert to video using the base64_to_video script
                        try:
                            import subprocess
                            script_path = os.path.join('new', 'base64_to_video.py')
                            output_filename = f"video_{job_id}.webp"
                            
                            result = subprocess.run([
                                'python', script_path, base64_filename, output_filename
                            ], capture_output=True, text=True)
                            
                            if result.returncode == 0:
                                print(f"🎥 Video saved as: {output_filename}")
                                # Clean up base64 file
                                os.remove(base64_filename)
                                return True
                            else:
                                print(f"❌ Error converting base64 to video: {result.stderr}")
                                return False
                        except Exception as e:
                            print(f"❌ Error running base64 converter: {e}")
                            return False
                    else:
                        print("❌ No video data found in output")
                        print(f"📋 Output keys: {list(output_data.keys()) if isinstance(output_data, dict) else 'Not a dict'}")
                        return False
                else:
                    print("❌ No output data found")
                    return False
            else:
                print(f"⏳ Job status is {status}, not completed yet")
                return False
        else:
            print(f"❌ Failed to check job status: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    # Use the job ID from your RunPod dashboard
    job_id = "808b186b-629a-48a0-93ff-f0b6a2a4b5b3-e2"
    
    print(f"🎬 Fetching completed video for job: {job_id}")
    success = fetch_completed_video(job_id)
    
    if success:
        print("✅ Video fetched successfully!")
    else:
        print("❌ Failed to fetch video")
