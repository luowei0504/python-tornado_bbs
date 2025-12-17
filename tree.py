
import os
ignore_list = ['.venv', '.git', '.idea', '__pycache__']
print('=== 项目主要目录结构 ===')
for item in sorted(os.listdir('.')):
    if item in ignore_list or item.startswith('.'):
        continue
    if os.path.isdir(item):
        print(f'📁 {item}/')
        for subitem in sorted(os.listdir(item)):
            print(f'   📄 {subitem}')
    else:
        print(f'📄 {item}')
