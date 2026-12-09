from enum import Enum
import re
from htmlnode import HTMLNode, ParentNode
from textnode import text_to_textnode,text_node_to_html_node,TextNode, TextType

def markdown_to_blocks(markdown):
    blocks = markdown.split("\n\n")
    result = []
    for block in blocks:
        block = block.strip()
        if block:
            result.append(block)
    return result


class BlockType(Enum):
    PARAGRAPH = 'paragraph'
    HEADING = 'heading'
    CODE = 'code'
    QUOTE = 'quote'
    UNORDERED_LIST = 'unordered_list'
    ORDERED_LIST = 'ordered_list'


def block_to_block_type(markdown):
    header_pattern = r"^(#{1,6}) (.*)$"
    match = re.match(header_pattern,markdown)
    if match:
        return BlockType.HEADING
    multicode_pattern =  r"^```(\w*)\n(.*?)\n```$"
    match = re.match(multicode_pattern,markdown,re.DOTALL)
    if match:
        return BlockType.CODE
    lines = markdown.split("\n")
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST
    if all(line.startswith(f"{i}. ") for i, line in enumerate(lines, start=1)):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH
    

def text_to_children(text):
    text_nodes = text_to_textnode(text)
    result = []
    for text_node in text_nodes:
        result.append(text_node_to_html_node(text_node))
    return result



def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    block_nodes = []
    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.CODE:
            text = block.split("\n",1)[1]
            if text.endswith("```"):
                text = text[:-3]
            children = text_node_to_html_node(TextNode(text, TextType.CODE))
            block_nodes.append(ParentNode("pre",[children]))
        elif block_type == BlockType.HEADING:
            text = block.lstrip('#')
            level = len(block) - len(text)
            text = text[1:]
            children = text_to_children(text)
            block_nodes.append(ParentNode(f"h{level}",children))
        elif block_type == BlockType.QUOTE:
            lines = block.split("\n")
            new_lines = []
            for line in lines:
                new_lines.append(line.lstrip(">").strip())
            content = " ".join(new_lines)
            children = text_to_children(content)
            block_nodes.append(ParentNode("blockquote",children))

        elif block_type == BlockType.UNORDERED_LIST:
            items = []
            for line in block.split("\n"):
                items.append(ParentNode("li", text_to_children(line[2:])))
            block_nodes.append(ParentNode("ul", items))
        elif block_type == BlockType.ORDERED_LIST:
            items = []
            for line in block.split("\n"):
                text = line.split(". ", 1)[1]
                items.append(ParentNode("li", text_to_children(text)))
            block_nodes.append(ParentNode("ol", items))
        elif block_type == BlockType.PARAGRAPH:
            lines = block.split("\n")
            paragraph_text = " ".join(line.strip() for line in lines)
            children = text_to_children(paragraph_text)
            block_nodes.append(ParentNode("p", children))
        else:
            raise ValueError("Invalid Tag")
    return ParentNode("div", block_nodes)