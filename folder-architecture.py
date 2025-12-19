import os
import re

def reconstruct_tree(text):
    """
    Fixes pasted trees where newlines were lost (collapsed into one line).
    It looks for tree patterns (├──, └──) preceded by indentation and 
    inserts newlines before them.
    """
    # If the text has very few newlines but looks like a tree, try to fix it
    if text.count('\n') < 2 and ('├──' in text or '└──' in text):
        print("⚡ Detect single-line paste. Reconstructing structure...")
        
        # Regex explanation:
        # ([│\s]*)       -> Capture any sequence of Vertical Pipes or Spaces (Indentation)
        # (├──|└──)      -> ...that is immediately followed by a Branch Character
        # We replace this with "\n" + the captured group
        pattern = r'([│\s]*(?:├──|└──))'
        
        # Insert newline before the tree characters
        fixed_text = re.sub(pattern, r'\n\1', text)
        
        # Clean up: ensure the root item (start of string) doesn't get a weird newline
        return fixed_text.strip()
        
    return text

def parse_tree_structure(tree_text):
    """
    Parse tree structure and return list of (depth, name, is_file) tuples.
    Calculates depth based on character indentation length.
    """
    lines = tree_text.strip().split('\n')
    structure = []
    
    for line in lines:
        if not line.strip():
            continue
            
        # 1. Regex to separate the tree structure from the name
        #    Matches: (indentation)(branch_char)(name)
        match = re.match(r'^([│\s]*)(├──|└──)\s+(.+)$', line)
        
        if match:
            indent, branch, name = match.groups()
            
            # Standard tree format uses 4 characters per level ('│   ' or '    ')
            indent_length = len(indent)
            
            # Calculate depth: 1 (for the current branch) + indent levels
            depth = 1 + (indent_length // 4)
            
        else:
            # Logic for the Root item (e.g., "chat-app/")
            name = line.strip()
            depth = 0
            
            # If line is just a vertical pipe connector or empty, skip it
            if name == '│' or not name: 
                continue

        # Clean up the name
        name = name.strip()
        
        # Determine if file or folder
        # Logic: It's a file if it has an extension AND does not end with /
        is_file = '.' in name and not name.endswith('/')
        
        # Remove trailing slash for folder creation
        name = name.rstrip('/')
        
        structure.append((depth, name, is_file))
    
    return structure

def create_structure(structure, base_path='.'):
    """Create folders and files from parsed structure."""
    if not structure:
        print("❌ No valid structure found!")
        return
    
    path_stack = [base_path]
    print(f"\n📁 Creating structure...\n")
    
    for depth, name, is_file in structure:
        # Adjust path stack to current depth
        path_stack = path_stack[:depth + 1]
        
        full_path = os.path.join(*path_stack, name)
        
        try:
            if is_file:
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, 'w', encoding='utf-8') as f:
                    pass
                print(f"  📄 Created file: {full_path}")
            else:
                os.makedirs(full_path, exist_ok=True)
                print(f"  📁 Created folder: {full_path}")
                path_stack.append(name)
        except Exception as e:
            print(f"  ❌ Error creating {full_path}: {e}")
    
    print(f"\n✅ Structure created successfully!\n")

def preview_structure(structure, base_path):
    """Show what will be created."""
    print("\n" + "="*60)
    print("📋 Preview of structure to be created:")
    print("="*60)
    
    path_stack = [base_path]
    
    for depth, name, is_file in structure:
        path_stack = path_stack[:depth + 1]
        indent = "  " * depth
        icon = "📄" if is_file else "📁"
        print(f"{indent}{icon} {name}")
        
        if not is_file:
            path_stack.append(name)
    
    print("="*60)

def main():
    print("="*60)
    print("🌳 Universal Folder & File Structure Creator")
    print("="*60)
    print("\nHow would you like to provide the folder structure?")
    print("1. Paste structure directly")
    print("2. Read from file")
    print("\nChoose option (1 or 2): ", end="")
    
    choice = input().strip()
    tree_text = ""
    
    if choice == "2":
        filename = input("Enter filename: ").strip()
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                tree_text = f.read()
        except FileNotFoundError:
            print(f"❌ Error: File '{filename}' not found!")
            return
    else:
        print("\nPaste your folder structure below:")
        print("(Press Ctrl+Z then Enter on Windows, or Ctrl+D on Linux/Mac)\n")
        lines = []
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass
        tree_text = '\n'.join(lines)
    
    if not tree_text.strip():
        print("❌ No structure provided!")
        return
    
    # --- FIX: Reconstruct tree if pasted as one line ---
    tree_text = reconstruct_tree(tree_text)
    # ---------------------------------------------------

    print("\n🔍 Parsing structure...")
    structure = parse_tree_structure(tree_text)
    
    if not structure:
        print("❌ Could not parse the structure. Please check the format.")
        return
    
    # Show preview
    preview_structure(structure, os.getcwd())
    
    # Confirm
    confirm = input("\nCreate this structure? (y/n): ").strip().lower()
    
    if confirm == 'y':
        create_structure(structure, '.')
    else:
        print("❌ Cancelled.")

if __name__ == "__main__":
    main()