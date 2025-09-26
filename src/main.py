import os
import shutil
from block_markdown import markdown_to_html_node, extract_title
from pathlib import Path
import sys

def copy_static(src, dst):
    for name in os.listdir(src):
        src_path = os.path.join(src, name)
        dst_path = os.path.join(dst, name)

        if os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
            print(f"copied {src_path} -> {dst_path}")
        elif os.path.isdir(src_path):
            if not os.path.exists(dst_path):
                os.mkdir(dst_path)
            copy_static(src_path, dst_path)

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, "r", encoding="utf-8") as f:
        md_contents = f.read()

    with open(template_path, "r", encoding="utf-8") as f:
        temp_contents = f.read()

    html = markdown_to_html_node(md_contents).to_html()

    title = extract_title(md_contents)
    final_html = temp_contents.replace("{{ Title }}", title).replace("{{ Content }}", html).replace('href="/', 'href="' + basepath).replace('src="/', 'src="' + basepath)

    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f"Page generated successfully at {dest_path}")


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for filename in os.listdir(dir_path_content):
        from_path = os.path.join(dir_path_content, filename)
        dest_path = os.path.join(dest_dir_path, filename)
        if os.path.isfile(from_path):
            dest_path = Path(dest_path).with_suffix(".html")
            generate_page(from_path, template_path, dest_path, basepath)
        else:
            # Create the destination directory if it doesn't exist
            if not os.path.exists(dest_path):
                os.makedirs(dest_path, exist_ok=True)
            generate_pages_recursive(from_path, template_path, dest_path, basepath)


def main():
    if len(sys.argv) > 1:
        basepath = sys.argv[1]
    else:
        basepath = "/"

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = os.path.join(project_root, "static")
    dst = os.path.join(project_root, "docs")

    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok= True)

    copy_static(src, dst)

    from_path = os.path.join(project_root, "content")
    template_path = os.path.join(project_root, "template.html")
    generate_pages_recursive(from_path, template_path, dst, basepath)

if __name__ == "__main__":
    main()