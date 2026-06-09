import os, shutil, sys
from textnode import markdown_to_html_node, extract_title
from pathlib import Path

if sys.argv[1] is not None:
    base_path = sys.argv[1]
else:
    base_path = "/"

def main():
    if os.path.exists("docs"):
        shutil.rmtree("docs")
    if not os.path.exists("docs"):
        os.mkdir("docs")
    recursion_of_doom("static", "docs")

def recursion_of_doom(src, dest):
    for name in os.listdir(src):
        src_path = os.path.join(src, name)
        dst_path = os.path.join(dest, name)
        if os.path.isdir(src_path):
            os.mkdir(dst_path)
            recursion_of_doom(src_path, dst_path)
        elif os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
    generate_pages_recursive("content", "template.html", "docs", base_path)

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r") as f: from_ = f.read()
    with open(template_path, "r") as f: template = f.read()
    content = markdown_to_html_node(from_).to_html()
    title = extract_title(from_)
    template = template.replace("{{ Title }}", title).replace("{{ Content }}", content)
    template = template.replace('href="/', 'href="' + basepath)
    template = template.replace('src="/', 'src="' + basepath)
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "w") as f: f.write(template)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for name in os.listdir(dir_path_content):
        src_path = os.path.join(dir_path_content, name)
        dst_path = os.path.join(dest_dir_path, name)
        if os.path.isdir(src_path):
            generate_pages_recursive(src_path, template_path, dst_path, basepath)
        elif os.path.isfile(src_path):
            dst_path = Path(dst_path).with_suffix(".html")
            generate_page(src_path, template_path, dst_path, basepath)

if __name__ == '__main__':
    main()