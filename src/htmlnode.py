
class HTMLNode:
    def __init__(self,tag=None,value=None,children=None,props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError()

    def props_to_html(self):
        if not self.props:
            return ""
        result = ""
        for k,v in self.props.items():
            result += f' {k}="{v}"'
        return result

    def __repr__(self):
        return f"HTMLNode({self.tag},{self.value},{self.children},{self.props})"


class LeafNode(HTMLNode):
    def __init__(self,tag,value,props=None):
        super().__init__(tag,value,None,props) 

    def to_html(self):
        if self.value is None:
            raise ValueError("All leaf nodes must have a value")
        props = self.props_to_html()
        if self.tag is None:
            return self.value
        else:
            return f"<{self.tag}{props}>{self.value}</{self.tag}>"

class ParentNode(HTMLNode):
    def __init__(self,tag,children,props=None):
        super().__init__(tag,None,children,props)

    def to_html(self):
        if not self.tag:
            raise ValueError("All Parent Nodes must have a Tag")
        if not self.children:
            raise ValueError("All Parent Nodes must have a children")
        props = self.props_to_html()
        
        result = ""
        for children in self.children:
            result += children.to_html()
        return f'<{self.tag}{props}>{result}</{self.tag}>'



