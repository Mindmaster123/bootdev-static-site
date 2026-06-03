import os, shutil

def main():
    pass

def recursion_of_doom():
    if os.path.exists("public"):
        shutil.rmtree("public")
    if not os.path.exists("public"):
        os.mkdir("public")
    source = "static"
    for name in os.listdir(source):
        full_source_path = os.path.join(source, name)
        if os.path.isdir(full_source_path):
            os.mkdir(full_source_path)
        elif os.path.isfile(full_source_path):
            shutil.copy(full_source_path, "public")

if __name__ == '__main__':
    main()