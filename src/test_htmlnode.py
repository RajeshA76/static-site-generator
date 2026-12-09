import unittest
from htmlnode import HTMLNode,LeafNode,ParentNode




class TestHTMLNode(unittest.TestCase):
    def test_empty_tag(self):
        node = HTMLNode(tag=None,value="raw text",children=None,props=None)
        self.assertIsNone(node.tag)
        self.assertEqual(node.value,"raw text")

    def test_empty_value(self):
        child = HTMLNode("span","child text")
        node = HTMLNode(tag="div",value=None,children=[child])
        self.assertIsNone(node.value)
        self.assertEqual(node.children,[child])

    def test_empty_children(self):
        node = HTMLNode(tag="p",value="some text")
        self.assertIsNone(node.children)
        self.assertEqual(node.value,"some text")

    def test_empty_props(self):
        node = HTMLNode(tag="p",value="some text")
        self.assertIsNone(node.props)
        self.assertEqual(node.props_to_html(),"")

    def test_empty_props_dict(self):
        node = HTMLNode(tag="p",value="some text",props={})
        self.assertEqual(node.props_to_html(),"")

    def test_defaults(self):
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_props_to_html_single(self):
        node = HTMLNode("a","link",props={"href":"https://www.google.com"})
        self.assertEqual(node.props_to_html(),' href="https://www.google.com"')

    def test_props_to_html_multiple(self):
        node = HTMLNode("a","link",props={"href":"https://www.google.com","target":"_blank"})
        self.assertEqual(node.props_to_html(),' href="https://www.google.com" target="_blank"')

    def test_to_html_not_implemented(self):
        node = HTMLNode("p","some text")
        with self.assertRaises(NotImplementedError):
            node.to_html()

    def test_repr(self):
        node = HTMLNode("p","some text",None,{"class":"intro"})
        self.assertEqual(repr(node),"HTMLNode(p,some text,None,{'class': 'intro'})")

class TestLeafNode(unittest.TestCase):
    def test_empty_value(self):
        node = LeafNode(tag="p",value=None)
        self.assertIsNone(node.value)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_empty_tag(self):
        node = LeafNode(tag=None,value="no tag in this text")
        self.assertIsNone(node.tag)
        self.assertEqual(node.to_html(),node.value)

class TestParentNode(unittest.TestCase):


    def test_empty_tag(self):
        child = LeafNode(tag="p",value="no tag in this text")
        node = ParentNode(tag=None,children=[child])
        self.assertIsNone(node.tag)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_empty_children(self):
        node =  ParentNode(tag="h1",children=[])
        with self.assertRaises(ValueError):
            node.to_html()

    def test_value(self):
        with self.assertRaises(TypeError):
            node = ParentNode(tag="h1",value="this is the heading tag")

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")


    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
    )

    def test_to_html_with_props(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node], {"class": "container"})
        self.assertEqual(
            parent_node.to_html(),
            '<div class="container"><span>child</span></div>',
        )

    def test_to_html_with_multiple_props(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node], {"class": "container", "id": "main"})
        self.assertEqual(
            parent_node.to_html(),
            '<div class="container" id="main"><span>child</span></div>',
        )

    def test_to_html_with_empty_props_dict(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node], {})
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_props_on_parent_and_child(self):
        child_node = LeafNode("a", "link", {"href": "https://www.google.com"})
        parent_node = ParentNode("p", [child_node], {"class": "intro"})
        self.assertEqual(
            parent_node.to_html(),
            '<p class="intro"><a href="https://www.google.com">link</a></p>',
        )

    def test_to_html_with_props_on_nested_parents(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node], {"class": "inner"})
        parent_node = ParentNode("div", [child_node], {"class": "outer"})
        self.assertEqual(
            parent_node.to_html(),
            '<div class="outer"><span class="inner"><b>grandchild</b></span></div>',
        )

    def test_props_do_not_leak_to_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node], {"class": "container"})
        self.assertEqual(child_node.to_html(), "<span>child</span>")
        self.assertIsNone(child_node.props)
        self.assertEqual(parent_node.props_to_html(), ' class="container"')




if __name__ == "__main__":
    unittest.main()
