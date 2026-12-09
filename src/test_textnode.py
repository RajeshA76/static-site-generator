import unittest
from textnode import (
    TextNode,
    TextType,
    text_node_to_html_node,
    split_node_delimiter,
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_images,
    split_nodes_links,
    text_to_textnode,
)


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_url(self):
        node = TextNode("this is text node with url",TextType.LINK,"https://www.google.co.in")
        node2 = TextNode("This is a text node", TextType.LINK)
        self.assertNotEqual(node,node2)

    def test_diff_type(self):
        with self.assertRaises(ValueError):
            TextNode("this is diff text type node","url","https://www.google.co.in")


class TestTextNode(unittest.TestCase):
    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_img(self):
        node = TextNode("this the image tag",TextType.IMAGE,url="https://www.google.co.in")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag,'img')
        self.assertIsNotNone(node.url)
        self.assertEqual(html_node.value,'')

    def test_anchor(self):
        node = TextNode("this the anchor tag",TextType.LINK,url="https://www.google.co.in")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag,'a')
        self.assertIsNotNone(node.url)


class TestSplitNodeDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "`", TextType.CODE),
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_bold(self):
        node = TextNode("This is **bold** text", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "**", TextType.BOLD),
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.TEXT),
            ],
        )

    def test_italic(self):
        node = TextNode("An _italic_ word", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "_", TextType.ITALIC),
            [
                TextNode("An ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_multiple_delimited_sections(self):
        node = TextNode("**one** and **two** here", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "**", TextType.BOLD),
            [
                TextNode("one", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("two", TextType.BOLD),
                TextNode(" here", TextType.TEXT),
            ],
        )

    def test_delimiter_at_start_and_end(self):
        node = TextNode("`whole thing`", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "`", TextType.CODE),
            [TextNode("whole thing", TextType.CODE)],
        )

    def test_no_delimiter(self):
        node = TextNode("plain text", TextType.TEXT)
        self.assertEqual(
            split_node_delimiter([node], "`", TextType.CODE),
            [TextNode("plain text", TextType.TEXT)],
        )

    def test_non_text_node_unchanged(self):
        node = TextNode("already **bold**", TextType.BOLD)
        self.assertEqual(
            split_node_delimiter([node], "**", TextType.BOLD),
            [node],
        )

    def test_multiple_nodes(self):
        nodes = [
            TextNode("a `b` c", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode("`d`", TextType.TEXT),
        ]
        self.assertEqual(
            split_node_delimiter(nodes, "`", TextType.CODE),
            [
                TextNode("a ", TextType.TEXT),
                TextNode("b", TextType.CODE),
                TextNode(" c", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://example.com"),
                TextNode("d", TextType.CODE),
            ],
        )

    def test_unmatched_delimiter_raises(self):
        node = TextNode("This is `broken code", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_node_delimiter([node], "`", TextType.CODE)

    def test_empty_list(self):
        self.assertEqual(split_node_delimiter([], "`", TextType.CODE), [])


class TestExtractMarkdownImage(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
        "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
    )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_multiple_images(self):
        matches = extract_markdown_images(
            "![first](https://example.com/a.png) and ![second](https://example.com/b.jpg)"
        )
        self.assertListEqual(
            [
                ("first", "https://example.com/a.png"),
                ("second", "https://example.com/b.jpg"),
            ],
            matches,
        )

    def test_no_images(self):
        self.assertListEqual([], extract_markdown_images("Just plain text here"))

    def test_empty_string(self):
        self.assertListEqual([], extract_markdown_images(""))

    def test_ignores_regular_links(self):
        matches = extract_markdown_images(
            "A [link](https://boot.dev) and an ![img](https://example.com/i.png)"
        )
        self.assertListEqual([("img", "https://example.com/i.png")], matches)

    def test_empty_alt_text(self):
        matches = extract_markdown_images("![](https://example.com/i.png)")
        self.assertListEqual([("", "https://example.com/i.png")], matches)

    def test_alt_text_with_spaces(self):
        matches = extract_markdown_images(
            "![a cute cat picture](https://example.com/cat.png)"
        )
        self.assertListEqual([("a cute cat picture", "https://example.com/cat.png")], matches)

    def test_image_at_start_and_end(self):
        matches = extract_markdown_images(
            "![start](/start.png) middle text ![end](/end.png)"
        )
        self.assertListEqual([("start", "/start.png"), ("end", "/end.png")], matches)

    def test_incomplete_syntax_not_matched(self):
        self.assertListEqual([], extract_markdown_images("![missing url] (no-parens)"))
        self.assertListEqual([], extract_markdown_images("![unclosed](https://x.com"))


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev)"
        )
        self.assertListEqual([("to boot dev", "https://www.boot.dev")], matches)

    def test_multiple_links(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            matches,
        )

    def test_no_links(self):
        self.assertListEqual([], extract_markdown_links("Just plain text here"))

    def test_empty_string(self):
        self.assertListEqual([], extract_markdown_links(""))

    def test_ignores_images(self):
        matches = extract_markdown_links(
            "An ![img](https://example.com/i.png) and a [link](https://boot.dev)"
        )
        self.assertListEqual([("link", "https://boot.dev")], matches)

    def test_empty_anchor_text(self):
        matches = extract_markdown_links("[](https://boot.dev)")
        self.assertListEqual([("", "https://boot.dev")], matches)

    def test_relative_url(self):
        matches = extract_markdown_links("See the [docs](/docs/index.html)")
        self.assertListEqual([("docs", "/docs/index.html")], matches)

    def test_link_at_start_and_end(self):
        matches = extract_markdown_links("[start](/a) middle text [end](/b)")
        self.assertListEqual([("start", "/a"), ("end", "/b")], matches)

    def test_incomplete_syntax_not_matched(self):
        self.assertListEqual([], extract_markdown_links("[missing url] (no-parens)"))
        self.assertListEqual([], extract_markdown_links("[unclosed](https://x.com"))


class TestSplitNodesImages(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            split_nodes_images([node]),
        )

    def test_single_image_with_trailing_text(self):
        node = TextNode("Look ![cat](/cat.png) here", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("Look ", TextType.TEXT),
                TextNode("cat", TextType.IMAGE, "/cat.png"),
                TextNode(" here", TextType.TEXT),
            ],
            split_nodes_images([node]),
        )

    def test_image_only(self):
        node = TextNode("![only](/only.png)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("only", TextType.IMAGE, "/only.png")],
            split_nodes_images([node]),
        )

    def test_adjacent_images(self):
        node = TextNode("![a](/a.png)![b](/b.png)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "/a.png"),
                TextNode("b", TextType.IMAGE, "/b.png"),
            ],
            split_nodes_images([node]),
        )

    def test_no_images_keeps_node(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_images([node]))

    def test_links_left_alone(self):
        node = TextNode("A [link](https://boot.dev) only", TextType.TEXT)
        self.assertListEqual([node], split_nodes_images([node]))

    def test_non_text_node_unchanged(self):
        node = TextNode("bold ![img](/i.png)", TextType.BOLD)
        self.assertListEqual([node], split_nodes_images([node]))

    def test_multiple_nodes(self):
        nodes = [
            TextNode("start ![x](/x.png)", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode("no image", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("start ", TextType.TEXT),
                TextNode("x", TextType.IMAGE, "/x.png"),
                TextNode("code", TextType.CODE),
                TextNode("no image", TextType.TEXT),
            ],
            split_nodes_images(nodes),
        )

    def test_empty_list(self):
        self.assertListEqual([], split_nodes_images([]))


class TestSplitNodesLinks(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
            ],
            split_nodes_links([node]),
        )

    def test_single_link_with_trailing_text(self):
        node = TextNode("Go [home](/) now", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("Go ", TextType.TEXT),
                TextNode("home", TextType.LINK, "/"),
                TextNode(" now", TextType.TEXT),
            ],
            split_nodes_links([node]),
        )

    def test_link_only(self):
        node = TextNode("[only](https://boot.dev)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("only", TextType.LINK, "https://boot.dev")],
            split_nodes_links([node]),
        )

    def test_adjacent_links(self):
        node = TextNode("[a](/a)[b](/b)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("a", TextType.LINK, "/a"),
                TextNode("b", TextType.LINK, "/b"),
            ],
            split_nodes_links([node]),
        )

    def test_no_links_keeps_node(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_links([node]))

    def test_images_left_alone(self):
        node = TextNode("An ![img](/i.png) only", TextType.TEXT)
        self.assertListEqual([node], split_nodes_links([node]))

    def test_link_next_to_image(self):
        node = TextNode("![img](/i.png) and [link](/l)", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("![img](/i.png) and ", TextType.TEXT),
                TextNode("link", TextType.LINK, "/l"),
            ],
            split_nodes_links([node]),
        )

    def test_non_text_node_unchanged(self):
        node = TextNode("italic [link](/l)", TextType.ITALIC)
        self.assertListEqual([node], split_nodes_links([node]))

    def test_multiple_nodes(self):
        nodes = [
            TextNode("see [docs](/docs)", TextType.TEXT),
            TextNode("pic", TextType.IMAGE, "/p.png"),
            TextNode("no link", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("see ", TextType.TEXT),
                TextNode("docs", TextType.LINK, "/docs"),
                TextNode("pic", TextType.IMAGE, "/p.png"),
                TextNode("no link", TextType.TEXT),
            ],
            split_nodes_links(nodes),
        )

    def test_empty_list(self):
        self.assertListEqual([], split_nodes_links([]))


class TestTextToTextNode(unittest.TestCase):
    def test_all_types(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        )
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnode(text),
        )

    def test_plain_text(self):
        self.assertListEqual(
            [TextNode("just plain text", TextType.TEXT)],
            text_to_textnode("just plain text"),
        )

    def test_only_bold(self):
        self.assertListEqual(
            [TextNode("bold", TextType.BOLD)],
            text_to_textnode("**bold**"),
        )

    def test_starts_and_ends_with_markup(self):
        self.assertListEqual(
            [
                TextNode("code", TextType.CODE),
                TextNode(" middle ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
            text_to_textnode("`code` middle _italic_"),
        )

    def test_multiple_of_same_type(self):
        self.assertListEqual(
            [
                TextNode("one", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("two", TextType.BOLD),
            ],
            text_to_textnode("**one** and **two**"),
        )

    def test_delimiters_inside_code_are_kept(self):
        self.assertListEqual(
            [
                TextNode("use ", TextType.TEXT),
                TextNode("**not bold**", TextType.CODE),
                TextNode(" here", TextType.TEXT),
            ],
            text_to_textnode("use `**not bold**` here"),
        )

    def test_image_and_link_together(self):
        self.assertListEqual(
            [
                TextNode("pic", TextType.IMAGE, "/p.png"),
                TextNode(" then ", TextType.TEXT),
                TextNode("docs", TextType.LINK, "/docs"),
            ],
            text_to_textnode("![pic](/p.png) then [docs](/docs)"),
        )

    def test_unmatched_delimiter_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnode("this **is broken")


if __name__ == "__main__":
    unittest.main()


