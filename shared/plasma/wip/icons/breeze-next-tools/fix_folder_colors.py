"""Make the candidate Breeze folder icons recolor correctly under KDE.
usage: fix.py SRC_DIR OUT_DIR   (copies the tree, links kept, fixes regular .svg files)"""
import sys,os,re,shutil,collections
src,out=sys.argv[1],sys.argv[2]
shutil.rmtree(out,ignore_errors=True); shutil.copytree(src,out,symlinks=True)
st=collections.Counter()
def retoken(tag,old,new):
    return re.sub(r'class="([^"]*)"',lambda m:'class="%s"'%' '.join(x for x in (new if t==old else t for t in m.group(1).split()) if x),tag)
def drop_class(tag,name,fill):
    if name not in tag: return tag
    if 'fill="currentColor"' not in tag: st['%s-without-currentColor'%name]+=1; return tag
    tag=re.sub(r'class="([^"]*)"',lambda m:'class="%s"'%' '.join(t for t in m.group(1).split() if t!=name),tag)
    tag=tag.replace(' class=""','').replace('fill="currentColor"','fill="%s"'%fill); return tag
def fix_tag(m):
    tag=m.group(0)
    if tag.startswith('<style'): return tag
    if 'ColorScheme-ActiveText' in tag:
        others=[t for t in re.search(r'class="([^"]*)"',tag).group(1).split() if t.startswith('ColorScheme-') and t!='ColorScheme-ActiveText']
        if others: tag=retoken(tag,'ColorScheme-ActiveText',''); st['ActiveText dropped (other color set)']+=1
        else: tag=retoken(tag,'ColorScheme-ActiveText','ColorScheme-Accent'); st['ActiveText->Accent']+=1
    if STRAY and ('ColorScheme-Background' in tag or 'ColorScheme-Text' in tag):
        # the stray sheet swapped these two; keep what the designer saw
        tag=re.sub(r'ColorScheme-(Background|Text)\b',lambda m:'ColorScheme-'+('Text' if m.group(1)=='Background' else 'Background'),tag); st['Text/Background swapped back']+=1
    if 'ColorScheme-Contrast' in tag: tag=drop_class(tag,'ColorScheme-Contrast','#000'); st['Contrast->#000']+=1
    if 'ColorScheme-Complement' in tag: tag=drop_class(tag,'ColorScheme-Complement','#fff'); st['Complement->#fff']+=1
    if tag.startswith('<use') and ' href=' in tag: tag=tag.replace(' href=',' xlink:href=',1); st['use href->xlink:href']+=1
    return tag
for root,_,files in os.walk(out):
    for f in files:
        p=os.path.join(root,f)
        if os.path.islink(p) or not f.endswith('.svg'): continue
        s0=s=open(p).read()
        # 1. stray dark stylesheet that overrides the theme colors
        s,n=re.subn(r'<style(?![^>]*current-color-scheme)[^>]*>[^<]*ColorScheme-ViewBackground[^<]*</style>','',s); st['stray dark style removed']+=n
        global STRAY; STRAY=bool(n)
        # 2. duplicate folder fill drawn twice (edit-only helper)
        s,n=re.subn(r'<use class="sync-color[^"]*"[^>]*>(</use>)?','',s); st['duplicate fill removed']+=n
        # 3. fix classes on elements
        s=re.sub(r'<[a-zA-Z][^>]*>',fix_tag,s)
        # 4. fallback color for renderers that don't apply KDE's sheet
        if 'ColorScheme-Accent' in s and 'id="current-color-scheme"' in s:
            m=re.search(r'(<style[^>]*id="current-color-scheme"[^>]*>)(.*?)(</style>)',s,re.S)
            if '.ColorScheme-Accent' not in m.group(2):
                s=s[:m.end(2)]+'  .ColorScheme-Accent       { color: #3daee9; }\n    '+s[m.end(2):]; st['Accent fallback added']+=1
        if 'xlink:href' in s and 'xmlns:xlink' not in s:
            s=s.replace('<svg ','<svg xmlns:xlink="http://www.w3.org/1999/xlink" ',1); st['xlink ns added']+=1
        if s!=s0: open(p,'w').write(s); st['files changed']+=1
        else: st['files unchanged']+=1
for k,v in sorted(st.items()): print('%6d  %s'%(v,k))
