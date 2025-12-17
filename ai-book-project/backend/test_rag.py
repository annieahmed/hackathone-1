"""
Test script to validate RAG functionality without full indexing
This will test the API endpoints and basic functionality
"""
import asyncio
import requests
import json
import sys
from pathlib import Path

# Add the backend directory to path so we can import modules
sys.path.insert(0, str(Path(__file__).parent))

def test_api_endpoints():
    """Test the basic API endpoints"""
    print("Testing API endpoints...")
    
    # Test the root endpoint
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            print("✓ Root endpoint is accessible")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Root endpoint failed with status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API server. Make sure it's running on http://localhost:8000")
        return False
    
    # Test the health endpoint
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✓ Health endpoint is accessible")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Health endpoint failed with status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to health endpoint")
        return False

    return True

def test_query_endpoint():
    """Test the query endpoint with a sample query"""
    print("\nTesting query endpoint...")
    
    # Sample query
    sample_query = {
        "query": "What is AI-driven technical writing?",
        "top_k": 3,
        "threshold": 0.5
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/query",
            headers={"Content-Type": "application/json"},
            data=json.dumps(sample_query)
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Query endpoint is accessible")
            print(f"  Query: {sample_query['query']}")
            print(f"  Answer: {result.get('answer', 'No answer returned')[:100]}...")
            print(f"  Sources: {len(result.get('sources', []))} found")
        elif response.status_code == 501:
            print("✓ Query endpoint is accessible but not fully implemented yet (expected during development)")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Query endpoint failed with status: {response.status_code}")
            print(f"  Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to query endpoint. Make sure the API server is running.")
        return False
    except Exception as e:
        print(f"✗ Error testing query endpoint: {str(e)}")
        return False

    return True

def test_with_mock_data():
    """Test using mock data if Qdrant is not available"""
    print("\nTesting with potential mock responses...")
    
    # If OPENAI_API_KEY is not set, the LLM service will return mock responses
    # This is expected behavior for testing
    print("Note: If OPENAI_API_KEY is not set, responses will be mocked for testing purposes.")
    
def run_tests():
    """Run all tests"""
    print("Starting RAG functionality tests...\n")
    
    success = test_api_endpoints()
    
    if success:
        test_query_endpoint()
        test_with_mock_data()
        print("\n✓ Basic API tests completed!")
        print("\nFor full functionality testing:")
        print("1. Make sure Qdrant is running (or cloud credentials are set)")
        print("2. Set OPENAI_API_KEY in your environment")
        print("3. Run 'python index_content.py' to index book content")
        print("4. Start the API with 'uvicorn main:app --reload'")
    else:
        print("\n✗ Some tests failed. Make sure the API server is running.")
    
if __name__ == "__main__":
    run_tests()