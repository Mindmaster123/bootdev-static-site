import os, shutil
from textnode import generate_pages_recursive

def main():
    if os.path.exists("public"):
        shutil.rmtree("public")
    if not os.path.exists("public"):
        os.mkdir("public")
    recursion_of_doom("static", "public")

def recursion_of_doom(src, dest):
    for name in os.listdir(src):
        src_path = os.path.join(src, name)
        dst_path = os.path.join(dest, name)
        if os.path.isdir(src_path):
            os.mkdir(dst_path)
            recursion_of_doom(src_path, dst_path)
        elif os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
    generate_pages_recursive("content", "template.html", "public")

if __name__ == '__main__':
    main()