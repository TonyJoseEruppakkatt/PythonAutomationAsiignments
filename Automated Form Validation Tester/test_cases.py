
test_cases = [
    {
        "test_id": "TC01",
        "test_name": "Valid Registration",
        "data": {
            "name": "John Smith",
            "email": "john@gmail.com",
            "password": "Password123",
            "confirm_password": "Password123",
            "phone": "9876543210"
        },
        "expected_message": "Registration successful!",
        "expected_selector": "#success",
        "expected_success": True
    },

    {
        "test_id": "TC02",
        "test_name": "All Fields Empty",
        "data": {
            "name": "",
            "email": "",
            "password": "",
            "confirm_password": "",
            "phone": ""
        },
        "expected_message": "Name is required",
        "expected_selector": "#name_error",
        "expected_success": False
    },

    {
        "test_id": "TC03",
        "test_name": "Empty Email",
        "data": {
            "name": "John Smith",
            "email": "",
            "password": "Password123",
            "confirm_password": "Password123",
            "phone": "9876543210"
        },
        "expected_message": "Email is required",
        "expected_selector": "#email_error",
        "expected_success": False
    },

    {
        "test_id": "TC04",
        "test_name": "Invalid Email",
        "data": {
            "name": "John Smith",
            "email": "john123",
            "password": "Password123",
            "confirm_password": "Password123",
            "phone": "9876543210"
        },
        "expected_message": "Invalid email format",
        "expected_selector": "#email_error",
        "expected_success": False
    },

    {
        "test_id": "TC05",
        "test_name": "Weak Password",
        "data": {
            "name": "John Smith",
            "email": "john@gmail.com",
            "password": "123",
            "confirm_password": "123",
            "phone": "9876543210"
        },
        "expected_message": "Password must contain at least 8 characters",
        "expected_selector": "#password_error",
        "expected_success": False
    },

    {
        "test_id": "TC06",
        "test_name": "Invalid Phone Number",
        "data": {
            "name": "John Smith",
            "email": "john@gmail.com",
            "password": "Password123",
            "confirm_password": "Password123",
            "phone": "98AB543210"
        },
        "expected_message": "Phone number must contain exactly 10 digits",
        "expected_selector": "#phone_error",
        "expected_success": False
    },

    {
        "test_id": "TC07",
        "test_name": "Password Mismatch",
        "data": {
            "name": "John Smith",
            "email": "john@gmail.com",
            "password": "Password123",
            "confirm_password": "Different123",
            "phone": "9876543210"
        },
        "expected_message": "Passwords do not match",
        "expected_selector": "#confirm_error",
        "expected_success": False
    }
]
