"""pack.py man out_folder : the finished man with light and camera, and the posable one with cloth, everything inside the files"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common
who,out=sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=common.TMP+who+'_1.blend',use_scripts=False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('fin_')]; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,who+'_rig_and_cloth.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=common.TMP+who+'.blend',use_scripts=False); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,who+'.blend'),compress=True)
