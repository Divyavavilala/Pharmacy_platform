"""
Application entry point.
Run with: python run.py
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    print("\n🏥 Pharmacy Chain Operations Platform")
    print("━" * 40)
    print("  Running at: http://localhost:5000")
    print("  Default users:")
    print("    admin       / admin123")
    print("    pharmacist1 / pharma123")
    print("━" * 40 + "\n")
    app.run(debug=True, port=5000)
