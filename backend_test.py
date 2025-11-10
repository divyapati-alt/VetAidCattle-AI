import requests
import sys
import json
from datetime import datetime

class VetAidAPITester:
    def __init__(self, base_url="https://bovine-medic.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.cattle_id = None

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "status": "PASSED" if success else "FAILED",
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                try:
                    error_detail = response.json()
                    details += f", Response: {error_detail}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return response.json()
                except:
                    return response.text
            return None

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return None

    def test_api_root(self):
        """Test API root endpoint"""
        return self.run_test("API Root", "GET", "", 200)

    def test_create_cattle(self):
        """Test creating cattle"""
        cattle_data = {
            "name": "Test Cow Bella",
            "tag_number": "TEST-001",
            "breed": "Holstein",
            "age": 3,
            "weight": 450.5,
            "gender": "Female",
            "last_checkup": "2024-01-15"
        }
        
        result = self.run_test("Create Cattle", "POST", "cattle", 200, cattle_data)
        if result and 'id' in result:
            self.cattle_id = result['id']
            print(f"Created cattle with ID: {self.cattle_id}")
        return result

    def test_get_all_cattle(self):
        """Test getting all cattle"""
        return self.run_test("Get All Cattle", "GET", "cattle", 200)

    def test_get_cattle_by_id(self):
        """Test getting specific cattle by ID"""
        if not self.cattle_id:
            self.log_test("Get Cattle by ID", False, "No cattle ID available")
            return None
        return self.run_test("Get Cattle by ID", "GET", f"cattle/{self.cattle_id}", 200)

    def test_update_cattle(self):
        """Test updating cattle"""
        if not self.cattle_id:
            self.log_test("Update Cattle", False, "No cattle ID available")
            return None
        
        update_data = {
            "weight": 460.0,
            "health_status": "healthy"
        }
        return self.run_test("Update Cattle", "PUT", f"cattle/{self.cattle_id}", 200, update_data)

    def test_disease_prediction(self):
        """Test disease prediction with AI"""
        prediction_data = {
            "cattle_id": self.cattle_id,
            "cattle_name": "Test Cow Bella",
            "symptoms": "fever, loss of appetite, coughing",
            "additional_info": "Started showing symptoms yesterday"
        }
        
        print("🤖 Testing AI Disease Prediction (this may take a few seconds)...")
        result = self.run_test("Disease Prediction", "POST", "predict-disease", 200, prediction_data)
        
        if result:
            print(f"   Prediction: {result.get('prediction', 'N/A')[:100]}...")
            print(f"   Actions: {result.get('recommended_actions', 'N/A')[:100]}...")
        
        return result

    def test_create_health_record(self):
        """Test creating health record"""
        if not self.cattle_id:
            self.log_test("Create Health Record", False, "No cattle ID available")
            return None
            
        record_data = {
            "cattle_id": self.cattle_id,
            "cattle_name": "Test Cow Bella",
            "diagnosis": "Respiratory infection",
            "symptoms": "Coughing, nasal discharge, fever",
            "treatment": "Antibiotics, rest, monitoring",
            "veterinarian": "Dr. Smith",
            "notes": "Monitor for 7 days"
        }
        
        return self.run_test("Create Health Record", "POST", "health-records", 200, record_data)

    def test_get_cattle_health_records(self):
        """Test getting health records for specific cattle"""
        if not self.cattle_id:
            self.log_test("Get Cattle Health Records", False, "No cattle ID available")
            return None
        return self.run_test("Get Cattle Health Records", "GET", f"health-records/{self.cattle_id}", 200)

    def test_get_all_health_records(self):
        """Test getting all health records"""
        return self.run_test("Get All Health Records", "GET", "health-records", 200)

    def test_get_diseases(self):
        """Test getting disease library"""
        result = self.run_test("Get Diseases", "GET", "diseases", 200)
        if result and isinstance(result, list):
            print(f"   Found {len(result)} diseases in library")
        return result

    def test_get_disease_by_id(self):
        """Test getting specific disease"""
        # First get all diseases to get an ID
        diseases = self.test_get_diseases()
        if diseases and len(diseases) > 0:
            disease_id = diseases[0]['id']
            return self.run_test("Get Disease by ID", "GET", f"diseases/{disease_id}", 200)
        else:
            self.log_test("Get Disease by ID", False, "No diseases available")
            return None

    def test_delete_cattle(self):
        """Test deleting cattle (cleanup)"""
        if not self.cattle_id:
            self.log_test("Delete Cattle", False, "No cattle ID available")
            return None
        return self.run_test("Delete Cattle", "DELETE", f"cattle/{self.cattle_id}", 200)

    def run_all_tests(self):
        """Run all API tests"""
        print(f"🧪 Starting VetAid API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 60)

        # Test API availability
        self.test_api_root()
        
        # Test cattle management
        self.test_create_cattle()
        self.test_get_all_cattle()
        self.test_get_cattle_by_id()
        self.test_update_cattle()
        
        # Test AI disease prediction
        self.test_disease_prediction()
        
        # Test health records
        self.test_create_health_record()
        self.test_get_cattle_health_records()
        self.test_get_all_health_records()
        
        # Test disease library
        self.test_get_diseases()
        self.test_get_disease_by_id()
        
        # Cleanup
        self.test_delete_cattle()

        # Print summary
        print("=" * 60)
        print(f"📊 Test Summary:")
        print(f"   Total Tests: {self.tests_run}")
        print(f"   Passed: {self.tests_passed}")
        print(f"   Failed: {self.tests_run - self.tests_passed}")
        print(f"   Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    tester = VetAidAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'total_tests': tester.tests_run,
            'passed_tests': tester.tests_passed,
            'success_rate': (tester.tests_passed/tester.tests_run)*100 if tester.tests_run > 0 else 0,
            'results': tester.test_results
        }, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())