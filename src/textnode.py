import re
from enum import Enum
from htmlnode import LeafNode


class TextType(Enum):
	TEXT = 'text'
	BOLD = 'bold'
	ITALIC = 'italic'
	CODE = 'code'
	LINK = 'link'
	IMAGE = 'image'

class TextNode:
	def __init__(self,text,text_type,url=None):
		self.text = text
		self.text_type = TextType(text_type)
		self.url = url

	def __eq__(self,other):
		if self.text == other.text and self.text_type == other.text_type and self.url == other.url:
			return True
		return False

	def __repr__(self):
		return f"TextNode({self.text},{self.text_type},{self.url})"
			


def text_node_to_html_node(text_node: TextNode) -> LeafNode:
    match text_node.text_type:
        case TextType.BOLD:
            return LeafNode(tag="b",value=text_node.text)
        case TextType.ITALIC:
            return LeafNode(tag="i",value=text_node.text)
        case TextType.TEXT:
            return LeafNode(tag=None,value=text_node.text)
        case TextType.IMAGE:
            return LeafNode(tag="img",value="",props={"src":text_node.url,"alt":text_node.text})
        case TextType.LINK:
            return LeafNode(tag="a",value=text_node.text,props={"href":text_node.url})
        case TextType.CODE:
            return LeafNode(tag="code",value=text_node.text)
        case _:
            raise ValueError("Invalid Text Type")

def split_node_delimiter(old_nodes: list[TextNode], delimiter: str,text_type:
                         TextType) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type == TextType.TEXT:
            nodes = old_node.text.split(delimiter)
            if len(nodes) % 2 == 0:
                raise ValueError(
                f"Invalid Markdown syntax: unmatched delimiter {delimiter}"
            )
            for index,node_text in enumerate(nodes):
                if node_text == "":
                    continue

                if index % 2 == 0:
                    new_nodes.append(TextNode(text=node_text,text_type=TextType.TEXT))
                else:
                    new_nodes.append(TextNode(text=node_text,text_type=text_type))

        else:
            new_nodes.append(old_node)
    return new_nodes

def extract_markdown_images(text):
    matches = re.findall(r"!\[(.*?)\]\((.*?)\)",text)
    return matches

def extract_markdown_links(text):
    matches = re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)",text)
    return matches

def split_nodes_images(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
 
        text = old_node.text
        images = extract_markdown_images(text)
        if not images:
            new_nodes.append(old_node)
            continue

        for alt,url in images:
            sections = text.split(f"![{alt}]({url})",1)
            if len(sections) != 2:
                raise ValueError("Invalid Markdown")
            if sections[0]:
                new_nodes.append(TextNode(text=sections[0],text_type=TextType.TEXT))
            new_nodes.append(TextNode(text=alt,url=url,text_type=TextType.IMAGE))
            text = sections[1]
        if text:
            new_nodes.append(TextNode(text=text,text_type=TextType.TEXT))
    
    return new_nodes
        

def split_nodes_links(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        
        text = old_node.text
        links = extract_markdown_links(text)
        if not links:
            new_nodes.append(old_node)
            continue

        for txt,href in links:
            sections = text.split(f"[{txt}]({href})",1)
            if len(sections) != 2:
                raise ValueError("Invalid Markdown")
            if sections[0]:
                new_nodes.append(TextNode(text=sections[0],text_type=TextType.TEXT))
            new_nodes.append(TextNode(text=txt,url=href,text_type=TextType.LINK))
            text = sections[1]
        if text:
            new_nodes.append(TextNode(text=text,text_type=TextType.TEXT))
    
    return new_nodes


def text_to_textnode(text):
    nodes = [TextNode(text=text,text_type=TextType.TEXT)]
    delimiter_types_tuples = [("`",TextType.CODE),("**",TextType.BOLD),("_",TextType.ITALIC)]
    for delimiter,text_type in delimiter_types_tuples:
        nodes = split_node_delimiter(old_nodes=nodes,delimiter=delimiter,text_type=text_type)
    nodes = split_nodes_images(nodes)
    nodes = split_nodes_links(nodes)    

    return nodes



