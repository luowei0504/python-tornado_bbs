def check_file_encoding(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"File {file_path} is UTF-8 encoded")
        return True
    except UnicodeDecodeError:
        print(f"File {file_path} is NOT UTF-8 encoded")
        return False

# Check auth_service.py
check_file_encoding('services/auth_service.py')

# Also check handlers/auth.py
check_file_encoding('handlers/auth.py')