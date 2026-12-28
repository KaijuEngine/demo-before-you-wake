"""Style the Kaiju web export from existing UI art. No loader script or manifest changes."""
import argparse, base64, re
from pathlib import Path

root=Path(__file__).resolve().parents[1]
def art(name):
    src=root/'Content'/'UI'/(name+'.svg')
    return 'data:image/svg+xml;base64,'+base64.b64encode(src.read_bytes()).decode('ascii')

# Kaiju raises ready on the first render. The WASM renderer still needs a
# frame to settle uploads. Keep the launch artwork through those two paints.
CURTAIN="""<script>
window.addEventListener('kaiju-ready', () => {
    const sheet = document.getElementById('loader');
    sheet.setAttribute('data-priming','');
    requestAnimationFrame(() => requestAnimationFrame(() => {
        sheet.removeAttribute('data-priming');
    }));
}, {once:true});
</script>"""

def launch(folder):
    page=folder/'index.html'
    old=page.read_text(encoding='utf8')
    if 'id="folio"' in old:
        old=re.sub(r'<!-- spring -->.*?<!-- /spring -->','',old,flags=re.S)
        old=old.replace('<!-- bind --></div></div>','')
    old=re.sub(r'<!-- curtain -->.*?<!-- /curtain -->','',old,flags=re.S)
    assert all('id="'+s+'"' in old for s in ['status','loader','percent','kaiju','parts'])
    css=Path(__file__).with_suffix('.css').read_text(encoding='utf8')
    css=re.sub(r'SVG-(\w+)',lambda m:art(m[1]),css)
    result,n=re.subn(r'<style>.*?</style>',lambda _:'<style>\n'+css+'</style>',old,flags=re.S)
    assert n==1
    result,n=re.subn(r'<link rel="icon" [^>]*>',lambda _:'<link rel="icon" href="'+art('Porcelain')+'">',result)
    assert n==1
    start=result.index('<span id="percent"')
    end=result.index('</progress>',start)+len('</progress>')
    menu="""<!-- spring --><div id="folio">
    <div id="bird" aria-hidden="true"></div>
    <div id="lettering" role="img" aria-label="Before You Wake"></div>
    <div id="watch">The spring watch</div>
    <div id="tide" aria-hidden="true"></div>
    <div id="notice"><!-- /spring -->"""
    result=result[:start]+menu+result[start:end]+'<!-- bind --></div></div>'+result[end:]
    # Kaiju's smoke tool recognizes the 'Loading ' and 'Starting' prefixes.
    result=result.replace('role="status">Loading…','role="status">Loading Before You Wake…')
    assert 'role="status">Loading ' in result
    result=result.replace('</body>','<!-- curtain -->'+CURTAIN+'<!-- /curtain --></body>')
    assert result.count('id="folio"')==1
    page.write_bytes(result.encode('utf8'))
    print('Illustrated launch page',page,page.stat().st_size,'bytes')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,default=root/'build/web',nargs='?')
    launch(**vars(parser.parse_args()))
