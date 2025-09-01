#!/usr/bin/env python3
"""
Comprehensive test runner for FinReflectKG
Runs unit, integration, and performance tests with detailed reporting
"""

import sys
import os
import subprocess
import time
import json
from pathlib import Path
from typing import Dict, Any, List
import argparse

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


class TestRunner:
    """Comprehensive test runner for FinReflectKG."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.test_results: Dict[str, Any] = {}
        self.start_time = time.time()
        
    def run_command(self, command: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """Run a shell command."""
        try:
            result = subprocess.run(
                command,
                capture_output=capture_output,
                text=True,
                cwd=self.project_root,
                timeout=300  # 5 minute timeout
            )
            return result
        except subprocess.TimeoutExpired:
            print(f"❌ Command timed out: {' '.join(command)}")
            return subprocess.CompletedProcess(command, -1, "", "Command timed out")
        except Exception as e:
            print(f"❌ Error running command: {e}")
            return subprocess.CompletedProcess(command, -1, "", str(e))
    
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met."""
        print("🔍 Checking prerequisites...")
        
        # Check Python version
        python_version = sys.version_info
        if python_version < (3, 9):
            print(f"❌ Python 3.9+ required, got {python_version.major}.{python_version.minor}")
            return False
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        # Check if pytest is installed
        try:
            import pytest
            print(f"✅ pytest {pytest.__version__}")
        except ImportError:
            print("❌ pytest not installed. Install with: pip install pytest")
            return False
        
        # Check if required packages are installed
        required_packages = [
            "pytest-asyncio",
            "pytest-cov",
            "pytest-mock",
            "httpx"
        ]
        
        for package in required_packages:
            try:
                __import__(package.replace("-", "_"))
                print(f"✅ {package}")
            except ImportError:
                print(f"❌ {package} not installed. Install with: pip install {package}")
                return False
        
        # Check if src directory exists
        if not (self.project_root / "src").exists():
            print("❌ src directory not found")
            return False
        print("✅ src directory found")
        
        # Check if tests directory exists
        if not (self.project_root / "tests").exists():
            print("❌ tests directory not found")
            return False
        print("✅ tests directory found")
        
        return True
    
    def run_unit_tests(self) -> Dict[str, Any]:
        """Run unit tests."""
        print("\n🧪 Running unit tests...")
        
        start_time = time.time()
        
        # Run unit tests with coverage
        result = self.run_command([
            "python", "-m", "pytest",
            "tests/unit/",
            "-v",
            "--cov=src",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov/unit",
            "--cov-report=json:coverage/unit_coverage.json",
            "--junit-xml=test-results/unit-tests.xml"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        unit_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Unit tests passed")
        else:
            print("❌ Unit tests failed")
            print(result.stderr)
        
        return unit_results
    
    def run_integration_tests(self) -> Dict[str, Any]:
        """Run integration tests."""
        print("\n🔗 Running integration tests...")
        
        start_time = time.time()
        
        # Run integration tests
        result = self.run_command([
            "python", "-m", "pytest",
            "tests/integration/",
            "-v",
            "--cov=src",
            "--cov-append",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov/integration",
            "--cov-report=json:coverage/integration_coverage.json",
            "--junit-xml=test-results/integration-tests.xml"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        integration_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Integration tests passed")
        else:
            print("❌ Integration tests failed")
            print(result.stderr)
        
        return integration_results
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance tests."""
        print("\n⚡ Running performance tests...")
        
        start_time = time.time()
        
        # Run performance tests
        result = self.run_command([
            "python", "-m", "pytest",
            "tests/performance/",
            "-v",
            "--cov=src",
            "--cov-append",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov/performance",
            "--cov-report=json:coverage/performance_coverage.json",
            "--junit-xml=test-results/performance-tests.xml"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        performance_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Performance tests passed")
        else:
            print("❌ Performance tests failed")
            print(result.stderr)
        
        return performance_results
    
    def run_specific_tests(self, test_path: str) -> Dict[str, Any]:
        """Run tests from a specific path."""
        print(f"\n🎯 Running tests from: {test_path}")
        
        start_time = time.time()
        
        result = self.run_command([
            "python", "-m", "pytest",
            test_path,
            "-v",
            "--cov=src",
            "--cov-report=term-missing"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        specific_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Specific tests passed")
        else:
            print("❌ Specific tests failed")
            print(result.stderr)
        
        return specific_results
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests."""
        print("\n🚀 Running all tests...")
        
        start_time = time.time()
        
        # Run all tests with coverage
        result = self.run_command([
            "python", "-m", "pytest",
            "tests/",
            "-v",
            "--cov=src",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov/all",
            "--cov-report=json:coverage/all_coverage.json",
            "--cov-report=xml:coverage/coverage.xml",
            "--junit-xml=test-results/all-tests.xml"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        all_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ All tests passed")
        else:
            print("❌ Some tests failed")
            print(result.stderr)
        
        return all_results
    
    def generate_coverage_report(self) -> Dict[str, Any]:
        """Generate comprehensive coverage report."""
        print("\n📊 Generating coverage report...")
        
        # Create coverage directory
        coverage_dir = self.project_root / "coverage"
        coverage_dir.mkdir(exist_ok=True)
        
        # Run coverage report
        result = self.run_command([
            "python", "-m", "coverage", "report",
            "--show-missing",
            "--format=json"
        ])
        
        if result.returncode == 0:
            try:
                coverage_data = json.loads(result.stdout)
                print("✅ Coverage report generated")
                return coverage_data
            except json.JSONDecodeError:
                print("⚠️ Could not parse coverage JSON")
                return {}
        else:
            print("❌ Failed to generate coverage report")
            return {}
    
    def run_linting(self) -> Dict[str, Any]:
        """Run code linting."""
        print("\n🔍 Running code linting...")
        
        start_time = time.time()
        
        # Check if flake8 is available
        try:
            import flake8
            print("✅ flake8 found")
        except ImportError:
            print("⚠️ flake8 not installed, skipping linting")
            return {"success": True, "duration": 0, "skipped": True}
        
        # Run flake8
        result = self.run_command([
            "python", "-m", "flake8",
            "src/",
            "--max-line-length=100",
            "--extend-ignore=E203,W503"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        linting_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Code linting passed")
        else:
            print("❌ Code linting failed")
            print(result.stdout)
        
        return linting_results
    
    def run_type_checking(self) -> Dict[str, Any]:
        """Run type checking with mypy."""
        print("\n🔍 Running type checking...")
        
        start_time = time.time()
        
        # Check if mypy is available
        try:
            import mypy
            print("✅ mypy found")
        except ImportError:
            print("⚠️ mypy not installed, skipping type checking")
            return {"success": True, "duration": 0, "skipped": True}
        
        # Run mypy
        result = self.run_command([
            "python", "-m", "mypy",
            "src/",
            "--ignore-missing-imports",
            "--no-strict-optional"
        ])
        
        end_time = time.time()
        duration = end_time - start_time
        
        type_checking_results = {
            "success": result.returncode == 0,
            "duration": duration,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
        if result.returncode == 0:
            print("✅ Type checking passed")
        else:
            print("❌ Type checking failed")
            print(result.stdout)
        
        return type_checking_results
    
    def create_directories(self):
        """Create necessary directories for test results."""
        directories = [
            "test-results",
            "coverage",
            "htmlcov",
            "logs"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(exist_ok=True)
    
    def run_tests(self, test_type: str = "all", specific_path: str = None) -> Dict[str, Any]:
        """Run tests based on type."""
        print("🚀 FinReflectKG Test Runner")
        print("=" * 50)
        
        # Check prerequisites
        if not self.check_prerequisites():
            print("❌ Prerequisites not met. Exiting.")
            return {"success": False, "error": "Prerequisites not met"}
        
        # Create directories
        self.create_directories()
        
        # Run tests based on type
        if test_type == "unit":
            self.test_results["unit"] = self.run_unit_tests()
        elif test_type == "integration":
            self.test_results["integration"] = self.run_integration_tests()
        elif test_type == "performance":
            self.test_results["performance"] = self.run_performance_tests()
        elif test_type == "specific" and specific_path:
            self.test_results["specific"] = self.run_specific_tests(specific_path)
        elif test_type == "all":
            self.test_results["unit"] = self.run_unit_tests()
            self.test_results["integration"] = self.run_integration_tests()
            self.test_results["performance"] = self.run_performance_tests()
        
        # Run additional checks
        self.test_results["linting"] = self.run_linting()
        self.test_results["type_checking"] = self.run_type_checking()
        
        # Generate coverage report
        self.test_results["coverage"] = self.generate_coverage_report()
        
        # Calculate overall results
        self.calculate_overall_results()
        
        # Print summary
        self.print_summary()
        
        # Save results
        self.save_results()
        
        return self.test_results
    
    def calculate_overall_results(self):
        """Calculate overall test results."""
        total_tests = 0
        passed_tests = 0
        total_duration = 0
        
        for test_category, results in self.test_results.items():
            if isinstance(results, dict) and "success" in results:
                total_tests += 1
                if results["success"]:
                    passed_tests += 1
                if "duration" in results:
                    total_duration += results["duration"]
        
        self.test_results["overall"] = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "success_rate": (passed_tests / total_tests * 100) if total_tests > 0 else 0,
            "total_duration": total_duration
        }
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        
        overall = self.test_results.get("overall", {})
        print(f"Total Test Categories: {overall.get('total_tests', 0)}")
        print(f"Passed: {overall.get('passed_tests', 0)}")
        print(f"Failed: {overall.get('failed_tests', 0)}")
        print(f"Success Rate: {overall.get('success_rate', 0):.1f}%")
        print(f"Total Duration: {overall.get('total_duration', 0):.2f}s")
        
        print("\nDetailed Results:")
        for category, results in self.test_results.items():
            if category != "overall" and isinstance(results, dict):
                status = "✅ PASS" if results.get("success", False) else "❌ FAIL"
                duration = f"{results.get('duration', 0):.2f}s" if "duration" in results else "N/A"
                print(f"  {category.upper()}: {status} ({duration})")
        
        print("\nCoverage Reports:")
        print("  HTML: htmlcov/index.html")
        print("  JSON: coverage/")
        print("  XML: test-results/")
    
    def save_results(self):
        """Save test results to file."""
        results_file = self.project_root / "test-results" / "test_results.json"
        
        # Convert results to serializable format
        serializable_results = {}
        for key, value in self.test_results.items():
            if isinstance(value, dict):
                serializable_results[key] = {}
                for sub_key, sub_value in value.items():
                    if isinstance(sub_value, (str, int, float, bool)):
                        serializable_results[key][sub_key] = sub_value
                    else:
                        serializable_results[key][sub_key] = str(sub_value)
            else:
                serializable_results[key] = str(value)
        
        with open(results_file, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"\n💾 Test results saved to: {results_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="FinReflectKG Test Runner")
    parser.add_argument(
        "--type",
        choices=["all", "unit", "integration", "performance", "specific"],
        default="all",
        help="Type of tests to run"
    )
    parser.add_argument(
        "--path",
        help="Specific test path (required when type is 'specific')"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.type == "specific" and not args.path:
        print("❌ --path is required when --type is 'specific'")
        sys.exit(1)
    
    # Create test runner
    runner = TestRunner()
    
    # Run tests
    try:
        if args.type == "specific":
            results = runner.run_tests("specific", args.path)
        else:
            results = runner.run_tests(args.type)
        
        # Exit with appropriate code
        if results.get("success", False):
            sys.exit(0)
        else:
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⚠️ Tests interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
