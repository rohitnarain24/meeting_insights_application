import requests
import os
import time
import json
from config import API_HOST, API_PORT

# API base URL
API_URL = f"http://{API_HOST if API_HOST != '0.0.0.0' else 'localhost'}:{API_PORT}"

def test_api_connection():
    """Test connection to the API"""
    try:
        response = requests.get(f"{API_URL}/")
        if response.status_code == 200:
            print("✅ API connection successful")
            return True
        else:
            print(f"❌ API connection failed with status code {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API connection failed: {str(e)}")
        return False

def test_file_upload(test_file_path):
    """Test file upload functionality"""
    if not os.path.exists(test_file_path):
        print(f"❌ Test file not found: {test_file_path}")
        return None
    
    try:
        # Prepare test data
        with open(test_file_path, "rb") as f:
            files = {"file": (os.path.basename(test_file_path), f, "audio/mpeg")}
            data = {
                "title": "Test Meeting",
                "date": "2023-08-27",
                "participants": "Test User 1, Test User 2",
                "description": "This is a test meeting recording"
            }
            
            # Upload file
            response = requests.post(f"{API_URL}/upload", files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                meeting_id = result.get("meeting_id")
                print(f"✅ File upload successful. Meeting ID: {meeting_id}")
                return meeting_id
            else:
                print(f"❌ File upload failed with status code {response.status_code}: {response.text}")
                return None
    except Exception as e:
        print(f"❌ File upload failed: {str(e)}")
        return None

def test_meeting_retrieval(meeting_id):
    """Test meeting retrieval functionality"""
    if not meeting_id:
        print("❌ No meeting ID provided for retrieval test")
        return False
    
    try:
        # Wait for processing to complete (in a real test, you might want to implement polling)
        print("Waiting for meeting processing to complete...")
        time.sleep(10)  # Adjust based on expected processing time
        
        # Get meeting details
        response = requests.get(f"{API_URL}/meetings/{meeting_id}")
        
        if response.status_code == 200:
            meeting_data = response.json()
            print(f"✅ Meeting retrieval successful. Status: {meeting_data.get('status', 'unknown')}")
            
            # Print some meeting details
            print(f"Title: {meeting_data.get('title')}")
            print(f"Date: {meeting_data.get('date')}")
            
            if meeting_data.get('status') == 'completed':
                print(f"Summary: {meeting_data.get('summary', 'No summary available')}")
                print(f"Action Items: {len(meeting_data.get('action_items', []))}")
                print(f"Decisions: {len(meeting_data.get('decisions', []))}")
            
            return True
        else:
            print(f"❌ Meeting retrieval failed with status code {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Meeting retrieval failed: {str(e)}")
        return False

def test_search_functionality(query="test"):
    """Test search functionality"""
    try:
        data = {"query": query, "limit": 5}
        response = requests.post(f"{API_URL}/search", json=data)
        
        if response.status_code == 200:
            results = response.json()
            print(f"✅ Search successful. Found {len(results)} results for query '{query}'")
            return True
        else:
            print(f"❌ Search failed with status code {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Search failed: {str(e)}")
        return False

def run_tests():
    """Run all tests"""
    print("\n🔍 Running tests for Meeting Insights Extractor\n")
    
    # Test 1: API Connection
    print("\n📋 Test 1: API Connection")
    if not test_api_connection():
        print("❌ API connection test failed. Make sure the backend server is running.")
        return
    
    # Test 2: File Upload
    print("\n📋 Test 2: File Upload")
    print("Note: This test requires a test audio file. Please provide the path to a test audio file.")
    test_file_path = input("Enter path to test audio file (or press Enter to skip): ")
    
    meeting_id = None
    if test_file_path:
        meeting_id = test_file_upload(test_file_path)
    else:
        print("⏭️ File upload test skipped")
    
    # Test 3: Meeting Retrieval
    print("\n📋 Test 3: Meeting Retrieval")
    if meeting_id:
        test_meeting_retrieval(meeting_id)
    else:
        print("⏭️ Meeting retrieval test skipped (no meeting ID available)")
    
    # Test 4: Search Functionality
    print("\n📋 Test 4: Search Functionality")
    test_search_functionality()
    
    print("\n🏁 All tests completed!")

if __name__ == "__main__":
    run_tests()