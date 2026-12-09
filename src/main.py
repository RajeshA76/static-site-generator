from pathlib import Path
import shutil
import sys
from blocknode import markdown_to_html_node


def copy_files(src,dst):
	dst.mkdir(parents=True,exist_ok=True)
	print(f"Created directory: {dst}")
	for path in src.iterdir():
		target = dst / path.name
		if path.is_file():
			shutil.copy(path,target)
			print(f"Copied file: {path} -> {target}")
		elif path.is_dir():
			print(f"Entering directory: {path}")
			copy_files(path,target)


def extract_title(markdown):
	lines = markdown.split("\n")
	for line in lines:
		if line.startswith("# "):
			return line[2:].strip()
	raise Exception("No h1 header found in markdwon")



def generate_page(from_path,template_path,dest_path,basepath):
	print(f"Generating page from {from_path} to {dest_path} using {template_path}")
	content = Path(from_path).read_text(encoding="utf-8")
	template_content = Path(template_path).read_text(encoding="utf-8")
	md_to_html = markdown_to_html_node(content).to_html()
	title = extract_title(content)
	html = template_content.replace("{{ Title }}", title)
	html = html.replace("{{ Content }}", md_to_html)
	html = html.replace('href="/', f'href="{basepath}')
	html = html.replace('src="/', f'src="{basepath}')

	dest = Path(dest_path)
	dest.parent.mkdir(parents=True, exist_ok=True)
	dest.write_text(html, encoding="utf-8")


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
	for path in Path(dir_path_content).iterdir():
		target = Path(dest_dir_path) / path.name
		if path.is_file() and path.suffix == ".md":
			generate_page(path, template_path, target.with_suffix(".html"), basepath)
		elif path.is_dir():
			generate_pages_recursive(path, template_path, target, basepath)


	

def main():
	basepath = sys.argv[1] if len(sys.argv) > 1 else "/"

	PROJECT_ROOT = Path(__file__).resolve().parent.parent
	SOURCE_DIR = PROJECT_ROOT / 'static'
	DESTINATION_DIR = PROJECT_ROOT / 'docs'
	
	try:
		shutil.rmtree(DESTINATION_DIR)
	except FileNotFoundError:
		print(f"{DESTINATION_DIR} does not exist, nothing to delete")
	except Exception as err:
		print(f"Failed to delete {DESTINATION_DIR}: {err}")
		raise
	

	try:
		copy_files(SOURCE_DIR,DESTINATION_DIR)
	except Exception as err:
		print(f"Failed copy to  {DESTINATION_DIR}: {err}")
		raise

	generate_pages_recursive(
		PROJECT_ROOT / "content",
		PROJECT_ROOT / "template.html",
		DESTINATION_DIR,
		basepath,
	)


	

	
	

if __name__ == "__main__":
	main()
