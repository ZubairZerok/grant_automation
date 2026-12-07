import re
import os

def fix_yaxis(file_path, width=140, max_len=20):
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Add tickFormatter to YAxis
    pattern = re.compile(r'<YAxis ([^>]*)width=\{[0-9]+\}([^>]*)/>')
    replacement = '<YAxis \\1width={' + str(width) + '} tickFormatter={(val: any) => val.length > ' + str(max_len) + ' ? val.substring(0, ' + str(max_len) + ') + "..." : val}\\2/>'
    
    if pattern.search(code):
        code = pattern.sub(replacement, code)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)

fix_yaxis('app/src/app/page.tsx', 130, 20)
fix_yaxis('app/src/app/methods/page.tsx', 130, 20)
fix_yaxis('app/src/app/business/page.tsx', 130, 20)


def fix_duplicate_keys(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Fix key={p.id} -> key={`${p.id}-${i}`} and add index to map if missing
    # Example: .map((p: any) => ( <div key={p.id}
    pattern = re.compile(r'\.map\(\(([^,)]+)(?:\s*:\s*[^)]+)?\)\s*=>\s*\(\s*<([a-zA-Z]+)[^>]*?key=\{([^}]+)\}')
    
    def replacer(match):
        var_name = match.group(1).strip().split(':')[0]
        element = match.group(2)
        key_val = match.group(3)
        
        # Avoid double fixing
        if 'i' in key_val or 'index' in key_val:
            return match.group(0)
            
        full_match = match.group(0)
        # We need to replace the lambda arguments and the key
        # .map((var_name: any, i: number) => ( <element key={`${key_val}-${i}`}
        
        new_str = full_match.replace(f'({match.group(1)}', f'({match.group(1)}, i: number').replace(f'key={{{key_val}}}', f'key={{`${{{key_val}}}-${{i}}`}}')
        return new_str

    new_code = pattern.sub(replacer, code)
    if new_code != code:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_code)

for root, dirs, files in os.walk('app/src/app'):
    for file in files:
        if file.endswith('.tsx'):
            path = os.path.join(root, file)
            fix_duplicate_keys(path)

