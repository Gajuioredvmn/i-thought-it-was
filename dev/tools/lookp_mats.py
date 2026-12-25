import bl
def extra(M):
    M['nail']=bl.mat('nail',rough=.25,attr='Col',sss=.2,sssscale=.005,coat=.4); M['plastic']=bl.mat('plastic',rough=.32,attr='Col',coat=.3); M['metal']=bl.mat('metal',rough=.30,metal=.9,attr='Col'); M['redcap']=bl.mat('redcap',rough=.22,attr='Col',coat=.6,sss=.1,sssscale=.004); return M
