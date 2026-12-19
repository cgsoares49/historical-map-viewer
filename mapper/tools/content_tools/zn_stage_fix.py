import os, shutil, sys
ST = os.environ['TEMP'] + '/zf_stage'; shutil.rmtree(ST, ignore_errors=True); M = 'C:/My stuff/mapper'; EXP = r'C:\My stuff\ClaudeTest\mapper\exports'
for la, lo in (('130', '102'), ('130', '108'), ('130', '114'), ('125', '105'), ('125', '110'), ('125', '115')):
    for d in ('polareas', 'pols', 'coasts'): os.makedirs('%s/%s/%s' % (ST, d, la), exist_ok=True)
    shutil.copy('%s/polareas/%s/PAR%s.ASC' % (M, la, lo), '%s/polareas/%s/' % (ST, la)); shutil.copy('%s/pols/%s/POL%s.PRN' % (M, la, lo), '%s/pols/%s/' % (ST, la))
    for f in os.listdir('%s/coasts/%s' % (M, la)):
        if f.upper().startswith('CST%s' % lo): shutil.copy('%s/coasts/%s/%s' % (M, la, f), '%s/coasts/%s/' % (ST, la))
shutil.copy(EXP + '/PAR108_130_zhao234fix_draft.ASC', ST + '/polareas/130/PAR108.ASC'); shutil.copy(EXP + '/POL108_130_zhao234fix_draft.PRN', ST + '/pols/130/POL108.PRN'); print(ST)
