from enum import Enum
from htmlnode import LeafNode, ParentNode
import re, os
from pathlib import Path

class TextType(Enum):
    TEXT = "plain"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        return self.text == other.text and self.text_type == other.text_type and self.url == other.url

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"

def text_node_to_html_node(text_node):
    if text_node.text_type is TextType.TEXT:
        return LeafNode(None, text_node.text, None)
    elif text_node.text_type is TextType.BOLD:
        return LeafNode("b", text_node.text, None)
    elif text_node.text_type is TextType.ITALIC:
        return LeafNode("i", text_node.text, None)
    elif text_node.text_type is TextType.CODE:
        return LeafNode("code", text_node.text, None)
    elif text_node.text_type is TextType.LINK:
        return LeafNode("a", text_node.text, {"href": text_node.url})
    elif text_node.text_type is TextType.IMAGE:
        return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})
    else:
        raise TypeError(f"Unsupported text_type {text_node.text_type}")

def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_list = list()
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_list.append(node)
            continue
        sections = node.text.split(delimiter)
        if len(sections) % 2 == 0:
            raise Exception
        for i in range(len(sections)):
            if i % 2 == 0:
                if sections[i] != "":
                    new_list.append(TextNode(sections[i], TextType.TEXT))
            else:
                if sections[i] != "":
                    new_list.append(TextNode(sections[i], text_type))
    return new_list

def extract_markdown_images(text):
    matches = re.findall(r"!\[([^][]*)]\(([^()]*)\)", text)
    return matches

def extract_markdown_links(text):
    matches = re.findall(r"(?<!!)\[([^][]*)]\(([^()]*)\)", text)
    return matches

def split_nodes_image(old_nodes):
    new_list = list()
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_list.append(node)
            continue
        remaining = node.text
        for image_alt, image_link in extract_markdown_images(node.text):
            sections = remaining.split(f"![{image_alt}]({image_link})", 1)
            if sections[0] != "":
                new_list.append(TextNode(sections[0], TextType.TEXT))
            new_list.append(TextNode(image_alt, TextType.IMAGE, image_link))
            remaining = sections[1]
        if remaining != "":
            new_list.append(TextNode(remaining, TextType.TEXT))
    return new_list

def split_nodes_link(old_nodes):
    new_list = list()
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_list.append(node)
            continue
        remaining = node.text
        for anchor, url in extract_markdown_links(node.text):
            sections = remaining.split(f"[{anchor}]({url})", 1)
            if sections[0] != "":
                new_list.append(TextNode(sections[0], TextType.TEXT))
            new_list.append(TextNode(anchor, TextType.LINK, url))
            remaining = sections[1]
        if remaining != "":
            new_list.append(TextNode(remaining, TextType.TEXT))
    return new_list

def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes

def markdown_to_blocks(markdown):
    new_list = list()
    markdown = markdown.split("\n\n")
    for markdown_block in markdown:
        markdown_block = markdown_block.strip()
        if markdown_block != "":
            new_list.append(markdown_block)
    return new_list

class BlockType(Enum):
        PARAGRAPH = "paragraph"
        HEADING = "heading"
        CODE = "code"
        QUOTE = "quote"
        UNORDERED_LIST = "unordered_list"
        ORDERED_LIST = "ordered_list"

def block_to_block_type(block):
    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING
    elif block.startswith(">"):
        for line in block.split("\n"):
            if not line.startswith(">"):
                return BlockType.PARAGRAPH
        return BlockType.QUOTE
    elif block.startswith("- "):
        for line in block.split("\n"):
            if not line.startswith("- "):
                return BlockType.PARAGRAPH
        return BlockType.UNORDERED_LIST
    elif block.startswith("1. "):
        i = 1
        for line in block.split("\n"):
            if not line.startswith(f"{i}. "):
                return BlockType.PARAGRAPH
            i += 1
        return BlockType.ORDERED_LIST
    elif block.startswith("```") and block.endswith("```") and len(block.split("\n")) > 1:
        return BlockType.CODE
    return BlockType.PARAGRAPH

def markdown_to_html_node(markdown):
    markdown = markdown_to_blocks(markdown)
    block_nodes = []
    for mark in markdown:
        block_type = block_to_block_type(mark)
        if block_type == BlockType.UNORDERED_LIST:
            items = []
            for line in mark.split("\n"):
                text = line[2:]
                items.append(ParentNode("li", text_to_children(text)))
            block_nodes.append(ParentNode("ul", items))
        elif block_type == BlockType.ORDERED_LIST:
            items = []
            for i, line in enumerate(mark.split("\n")):
                text = line[len(f"{i + 1}. "):]
                items.append(ParentNode("li", text_to_children(text)))
            block_nodes.append(ParentNode("ol", items))
        elif block_type == BlockType.PARAGRAPH:
            paragraph = " ".join(line.strip() for line in mark.split("\n"))
            block_nodes.append(ParentNode("p", text_to_children(paragraph)))
        elif block_type == BlockType.QUOTE:
            lines = mark.split("\n")
            stripped = [line.lstrip(">").strip() for line in lines]
            text = " ".join(stripped)
            block_nodes.append(ParentNode("blockquote", text_to_children(text)))
        elif block_type == BlockType.CODE:
            text = "\n".join(line.strip() for line in mark.strip("`").split("\n")).strip("\n") + "\n"
            code_leaf = LeafNode("code", text)
            block_nodes.append(ParentNode("pre", [code_leaf]))
        elif block_type == BlockType.HEADING:
            count = mark.split(" ")[0].count("#")
            text = mark[count + 1:]
            block_nodes.append(ParentNode(f"h{count}", text_to_children(text)))
        else:
            raise Exception(f"Unknown block type: {block_type}")
    return ParentNode("div", block_nodes)

def text_to_children(text):
    return [text_node_to_html_node(node) for node in text_to_textnodes(text)]

def extract_title(markdown):
    if markdown.startswith("#"):
        return markdown[1:].strip()
    raise Exception

def generate_page(from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r") as f: from_ = f.read()
    with open(template_path, "r") as f: template = f.read()
    content = markdown_to_html_node(from_).to_html()
    title = extract_title(from_)
    template = template.replace("{{ Title }}", title).replace("{{ Content }}", content)
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "w") as f: f.write(template)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path):
    for name in os.listdir(dir_path_content):
        src_path = os.path.join(dir_path_content, name)
        dst_path = os.path.join(dest_dir_path, name)
        if os.path.isdir(src_path):
            generate_pages_recursive(src_path, template_path, dst_path)
        elif os.path.isfile(src_path):
            dst_path = Path(dst_path).with_suffix(".html")
            generate_page(src_path, template_path, dst_path)
