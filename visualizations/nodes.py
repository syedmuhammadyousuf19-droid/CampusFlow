import plotly.graph_objects as go


def diagram(root,rb=False):
    nodes,edges = [],[]
    def visit(p,d):
        if not p:
            return None
        index = len(nodes)
        nodes.append(None)
        children = [visit(c,d+1) for c in p.children]
        x = sum(children)/len(children) if children else len(nodes)
        if hasattr(p,'left') and len(children)==1:
            x += .35 if p.left else -.35
        nodes[index] = (x,-d,str(p.key),'#ef5675' if rb and p.red else '#5255be')
        edges.extend((x,-d,c,-d-1) for c in children)
        return x
    visit(root,0)
    return network(nodes,edges)


def network(nodes,edges):
    fig = go.Figure()
    fig.add_scatter(x=[v for a,b,c,d in edges for v in (a,c,None)],
                    y=[v for a,b,c,d in edges for v in (b,d,None)],
                    mode='lines',line_color='#97a4cc',hoverinfo='skip')
    if nodes:
        x,y,names,colors = zip(*nodes)
        fig.add_scatter(x=x,y=y,text=names,mode='markers+text',textposition='top center',
                        marker=dict(size=17,color=colors))
    fig.update_axes(visible=False) if hasattr(fig,'update_axes') else None
    return fig.update_layout(showlegend=False,xaxis_visible=False,yaxis_visible=False,
                             margin=dict(t=35,b=20,l=30,r=30),height=390)
