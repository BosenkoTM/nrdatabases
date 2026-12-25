import nbformat,sys
nb=nbformat.read(sys.argv[1],4); lim=int(sys.argv[2]) if len(sys.argv)>2 else 600
for i,c in enumerate(nb.cells):
    if c.cell_type=='code':
        out=''.join(o.get('text','') for o in c.outputs if o.output_type=='stream')+''.join(o.get('evalue','') for o in c.outputs if o.output_type=='error')
        src=c.source.split('\n'); print('---',i,(src[1] if len(src)>1 else src[0])[:80]); print(out[:lim] + (' ...['+str(len(out))+']' if len(out)>lim else ''))
