import unittest

from blocknode import markdown_to_blocks, block_to_block_type, BlockType, markdown_to_html_node


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_extra_newlines(self):
        md = """

First block



Second block   

"""
        self.assertEqual(markdown_to_blocks(md), ["First block", "Second block"])

    def test_empty_string(self):
        self.assertEqual(markdown_to_blocks(""), [])

    def test_only_whitespace(self):
        self.assertEqual(markdown_to_blocks("\n\n   \n\n"), [])

    def test_single_block(self):
        self.assertEqual(markdown_to_blocks("Just one line"), ["Just one line"])

    def test_heading_and_code_block(self):
        md = """# Heading

```
code here
```

> a quote"""
        self.assertEqual(
            markdown_to_blocks(md),
            ["# Heading", "```\ncode here\n```", "> a quote"],
        )


class TestBlockToBlockType(unittest.TestCase):
    # Headings
    def test_heading_levels_1_to_6(self):
        for level in range(1, 7):
            block = "#" * level + " Heading"
            self.assertEqual(block_to_block_type(block), BlockType.HEADING, block)

    def test_heading_seven_hashes_is_paragraph(self):
        self.assertEqual(block_to_block_type("####### Too many"), BlockType.PARAGRAPH)

    def test_heading_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("#NoSpace"), BlockType.PARAGRAPH)

    # Code
    def test_code_single_line(self):
        self.assertEqual(block_to_block_type("```\ncode\n```"), BlockType.CODE)

    def test_code_multiple_lines(self):
        block = "```\ndef f():\n    return 1\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_code_without_closing_backticks_is_paragraph(self):
        self.assertEqual(block_to_block_type("```\ncode"), BlockType.PARAGRAPH)

    # Quotes
    def test_quote_single_line(self):
        self.assertEqual(block_to_block_type("> a quote"), BlockType.QUOTE)

    def test_quote_multiple_lines_space_optional(self):
        self.assertEqual(block_to_block_type("> line one\n>line two"), BlockType.QUOTE)

    def test_quote_missing_marker_on_a_line_is_paragraph(self):
        self.assertEqual(block_to_block_type("> line one\nline two"), BlockType.PARAGRAPH)

    # Unordered lists
    def test_unordered_list(self):
        self.assertEqual(block_to_block_type("- one\n- two\n- three"), BlockType.UNORDERED_LIST)

    def test_unordered_list_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("-one\n-two"), BlockType.PARAGRAPH)

    def test_unordered_list_missing_marker_on_a_line_is_paragraph(self):
        self.assertEqual(block_to_block_type("- one\ntwo"), BlockType.PARAGRAPH)

    # Ordered lists
    def test_ordered_list(self):
        self.assertEqual(block_to_block_type("1. one\n2. two\n3. three"), BlockType.ORDERED_LIST)

    def test_ordered_list_not_starting_at_one_is_paragraph(self):
        self.assertEqual(block_to_block_type("2. one\n3. two"), BlockType.PARAGRAPH)

    def test_ordered_list_skipping_a_number_is_paragraph(self):
        self.assertEqual(block_to_block_type("1. one\n3. two"), BlockType.PARAGRAPH)

    def test_ordered_list_without_space_is_paragraph(self):
        self.assertEqual(block_to_block_type("1.one\n2.two"), BlockType.PARAGRAPH)

    # Paragraphs
    def test_paragraph(self):
        self.assertEqual(block_to_block_type("Just some text."), BlockType.PARAGRAPH)

    def test_paragraph_multiple_lines(self):
        self.assertEqual(block_to_block_type("Line one\nLine two"), BlockType.PARAGRAPH)

class TestBlockToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
    This is **bolded** paragraph
    text in a p
    tag here

    This is another paragraph with _italic_ text and `code` here

    """

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    # ---------- Headings ----------
    def test_heading_h1(self):
        node = markdown_to_html_node("# Heading one")
        self.assertEqual(node.to_html(), "<div><h1>Heading one</h1></div>")

    def test_heading_all_levels(self):
        for level in range(1, 7):
            md = "#" * level + f" Level {level}"
            self.assertEqual(
                markdown_to_html_node(md).to_html(),
                f"<div><h{level}>Level {level}</h{level}></div>",
                md,
            )

    def test_heading_with_inline_markdown(self):
        node = markdown_to_html_node("## A **bold** and _italic_ `heading`")
        self.assertEqual(
            node.to_html(),
            "<div><h2>A <b>bold</b> and <i>italic</i> <code>heading</code></h2></div>",
        )

    def test_heading_keeps_hashes_inside_text(self):
        node = markdown_to_html_node("### Issue #42 fixed")
        self.assertEqual(node.to_html(), "<div><h3>Issue #42 fixed</h3></div>")

    def test_multiple_headings(self):
        md = """
# Title

## Subtitle

###### Tiny
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Title</h1><h2>Subtitle</h2><h6>Tiny</h6></div>",
        )

    # ---------- Quotes ----------
    def test_quote_single_line(self):
        node = markdown_to_html_node("> This is a quote")
        self.assertEqual(
            node.to_html(), "<div><blockquote>This is a quote</blockquote></div>"
        )

    def test_quote_multiple_lines_joined_with_space(self):
        md = """
> This is a quote
> that spans
> multiple lines
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>This is a quote that spans multiple lines</blockquote></div>",
        )

    def test_quote_without_space_after_marker(self):
        md = ">no space here\n>  extra spaces here"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>no space here extra spaces here</blockquote></div>",
        )

    def test_quote_with_inline_markdown(self):
        md = "> A **bold** claim\n> with a [link](https://boot.dev)"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><blockquote>A <b>bold</b> claim with a <a href="https://boot.dev">link</a></blockquote></div>',
        )

    # ---------- Unordered lists ----------
    def test_unordered_list(self):
        md = """
- first
- second
- third
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul><li>first</li><li>second</li><li>third</li></ul></div>",
        )

    def test_unordered_list_single_item(self):
        self.assertEqual(
            markdown_to_html_node("- only one").to_html(),
            "<div><ul><li>only one</li></ul></div>",
        )

    def test_unordered_list_with_inline_markdown(self):
        md = "- **bold** item\n- _italic_ item\n- `code` item"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul>"
            "<li><b>bold</b> item</li>"
            "<li><i>italic</i> item</li>"
            "<li><code>code</code> item</li>"
            "</ul></div>",
        )

    def test_unordered_list_dash_inside_item_text(self):
        self.assertEqual(
            markdown_to_html_node("- well-known - item").to_html(),
            "<div><ul><li>well-known - item</li></ul></div>",
        )

    # ---------- Ordered lists ----------
    def test_ordered_list(self):
        md = """
1. first
2. second
3. third
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ol><li>first</li><li>second</li><li>third</li></ol></div>",
        )

    def test_ordered_list_single_item(self):
        self.assertEqual(
            markdown_to_html_node("1. only one").to_html(),
            "<div><ol><li>only one</li></ol></div>",
        )

    def test_ordered_list_double_digit_numbers(self):
        md = "\n".join(f"{i}. item {i}" for i in range(1, 12))
        expected = "".join(f"<li>item {i}</li>" for i in range(1, 12))
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            f"<div><ol>{expected}</ol></div>",
        )

    def test_ordered_list_with_inline_markdown(self):
        md = "1. **bold** step\n2. visit [site](https://example.com)"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><ol><li><b>bold</b> step</li><li>visit <a href="https://example.com">site</a></li></ol></div>',
        )

    # ---------- Mixed document ----------
    def test_full_document(self):
        md = """
# My Page

Intro paragraph with **bold**
on two lines.

> Wise words

- apple
- banana

1. one
2. two

```
x = **not bold**
```
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div>"
            "<h1>My Page</h1>"
            "<p>Intro paragraph with <b>bold</b> on two lines.</p>"
            "<blockquote>Wise words</blockquote>"
            "<ul><li>apple</li><li>banana</li></ul>"
            "<ol><li>one</li><li>two</li></ol>"
            "<pre><code>x = **not bold**\n</code></pre>"
            "</div>",
        )



if __name__ == "__main__":
    unittest.main()
