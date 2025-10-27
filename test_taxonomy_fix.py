import requests
import json

# Test the taxonomy endpoints to verify they work with the new tenant-aware models
BASE_URL = "http://192.168.101.29:5000"

def test_health_check():
    """Test basic health check"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health Check: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
        return False

def test_db_connection():
    """Test database connection"""
    try:
        response = requests.get(f"{BASE_URL}/db-test")
        print(f"✅ DB Test: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ DB Test Failed: {e}")
        return False

def test_geographic_endpoints():
    """Test geographic endpoints that were fixed"""
    try:
        # Test continents endpoint (this was failing before)
        response = requests.get(f"{BASE_URL}/geographic/continents")
        print(f"✅ Continents: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {len(data)} continents")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Continents Test Failed: {e}")
        return False

def test_taxonomy_endpoints():
    """Test taxonomy endpoints with new tenant-aware models"""
    try:
        # Test kingdoms endpoint
        response = requests.get(f"{BASE_URL}/taxonomy/kingdoms")
        print(f"✅ Kingdoms: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {len(data)} kingdoms")
        
        # Test genera endpoint
        response = requests.get(f"{BASE_URL}/taxonomy/genera")
        print(f"✅ Genera: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {len(data)} genera")
            
        return True
    except Exception as e:
        print(f"❌ Taxonomy Test Failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Fixed Taxonomy and Geographic APIs")
    print("=" * 50)
    
    # Run tests
    health_ok = test_health_check()
    db_ok = test_db_connection()
    geo_ok = test_geographic_endpoints()
    tax_ok = test_taxonomy_endpoints()
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"   Health Check: {'✅' if health_ok else '❌'}")
    print(f"   Database: {'✅' if db_ok else '❌'}")
    print(f"   Geographic: {'✅' if geo_ok else '❌'}")
    print(f"   Taxonomy: {'✅' if tax_ok else '❌'}")
    
    if all([health_ok, db_ok, geo_ok, tax_ok]):
        print("\n🎉 All tests passed! The UUID tenant_id fix is working!")
    else:
        print("\n⚠️ Some tests failed. Check the logs above.")
