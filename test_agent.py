"""
Test Cases for AI Autonomous Agent
-----------------------------------
Demonstrates two test inputs:
1. Standard Business Request
2. Complex Multi-Step Request with Ambiguity
"""

import json
import requests
import time

# Base URL for the API
BASE_URL = "http://localhost:8000"
AGENT_ENDPOINT = f"{BASE_URL}/agent"


class TestCase:
    """Base test case class"""
    
    def __init__(self, name: str, description: str, request_text: str):
        self.name = name
        self.description = description
        self.request_text = request_text
    
    def run(self):
        """Execute the test case"""
        print("\n" + "="*80)
        print(f"TEST CASE: {self.name}")
        print("="*80)
        print(f"\nDescription:\n{self.description}\n")
        print(f"Request:\n{self.request_text}\n")
        
        try:
            # Make API request
            payload = {"request": self.request_text}
            print("Sending request to agent...")
            print(f"Payload: {json.dumps(payload, indent=2)}\n")
            
            start_time = time.time()
            response = requests.post(AGENT_ENDPOINT, json=payload, timeout=60)
            elapsed_time = time.time() - start_time
            
            print(f"Response Status: {response.status_code}")
            print(f"Response Time: {elapsed_time:.2f} seconds\n")
            
            if response.status_code == 200:
                result = response.json()
                self._print_result(result)
                return True
            else:
                print(f"ERROR: {response.status_code}")
                print(response.text)
                return False
                
        except Exception as e:
            print(f"EXCEPTION: {str(e)}")
            return False
    
    def _print_result(self, result: dict):
        """Pretty print the result"""
        print("RESULT:")
        print("-" * 80)
        print(f"Status: {result.get('status')}")
        print(f"Document Type: {result.get('document_type')}")
        print(f"Reflection Status: {result.get('reflection')}")
        print(f"Processing Time: {result.get('processing_time')}")
        print(f"Generated Document: {result.get('document_name')}")
        print(f"File Path: {result.get('download_path')}")
        
        # Print execution plan
        print("\nExecution Plan:")
        for step in result.get('execution_plan', []):
            print(f"  Step {step.get('step')}: {step.get('task')}")
        
        # Print execution log
        if result.get('execution_log'):
            print("\nExecution Log:")
            for log_entry in result.get('execution_log', []):
                print(f"  • {log_entry}")


# Test Case 1: Standard Business Request
TEST_CASE_1 = TestCase(
    name="Standard Business Request",
    description="""
    A straightforward request for a business proposal document.
    This demonstrates the agent's ability to handle a clear, 
    well-defined requirement with standard parameters.
    """,
    request_text="""
    Create a business proposal for a software development company that wants to 
    pitch a web application development project to a potential client. Include 
    the company overview, project objectives, proposed solution, timeline (3 months), 
    team expertise, pricing structure with three tier options (basic, professional, 
    enterprise), and expected ROI. The target audience is a mid-size e-commerce company.
    """
)


# Test Case 2: Complex Multi-Step Request with Ambiguity
TEST_CASE_2 = TestCase(
    name="Complex Multi-Step Request with Ambiguity",
    description="""
    A complex, ambiguous request that requires the agent to:
    - Make reasonable assumptions about missing information
    - Decompose multiple interconnected requirements
    - Handle conflicting or unclear specifications
    - Demonstrate autonomous decision-making
    - Execute multi-step planning and reasoning
    
    This tests the agent's ability to handle real-world scenarios where
    requirements are incomplete or unclear.
    """,
    request_text="""
    We need a comprehensive technical strategy document for our company's digital 
    transformation initiative. We want to modernize our legacy systems but we're 
    not sure what technologies to use. We need something for the board meeting next 
    month. We have 50 employees and three offices in different cities. The document 
    should address cloud migration, data consolidation, API-first architecture, and 
    team training. Also include security considerations and how we'll maintain 
    business continuity during the transition. We need budget estimates but prefer 
    not to mention specific vendors. Make it executive-level but also technical 
    enough for the CTO and development team. Consider that we currently use a mix of 
    on-premise and cloud solutions. The transition should be phased over 12-18 months. 
    We have some budget constraints but ROI is critical. Please structure it so we 
    can present different phases to stakeholders and get buy-in incrementally.
    """
)


def run_all_tests():
    """Run all test cases"""
    print("\n" + "="*80)
    print("AUTONOMOUS AI AGENT TEST SUITE")
    print("="*80)
    
    # Check if API is running
    try:
        health = requests.get(f"{BASE_URL}/health", timeout=5)
        if health.status_code != 200:
            print("ERROR: API health check failed")
            return
    except Exception as e:
        print(f"ERROR: Cannot connect to API at {BASE_URL}")
        print(f"Make sure the FastAPI server is running!")
        print(f"Details: {str(e)}")
        return
    
    # Run test cases
    results = []
    
    print("\n[1/2] Running Test Case 1: Standard Request...")
    results.append(TEST_CASE_1.run())
    
    print("\n[2/2] Running Test Case 2: Complex Request...")
    results.append(TEST_CASE_2.run())
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")
    print("\nTest Complete!")


if __name__ == "__main__":
    run_all_tests()
