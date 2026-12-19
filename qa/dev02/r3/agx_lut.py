import bpy, numpy as np
sc = bpy.context.scene
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'; sc.view_settings.exposure = 0
N = 1024
lin = 2.0 ** np.linspace(-12, 5, N)
im = bpy.data.images.new('g', N, 1, float_buffer=True)
px = np.zeros((N, 4), np.float32); px[:, 0:3] = lin[:, None]; px[:, 3] = 1
im.pixels = px.ravel()
im.save_render(filepath='/home/claude/pim-3d/qa/dev02/r3/agx_lut.png', scene=sc)
np.save('/home/claude/pim-3d/qa/dev02/r3/agx_lin.npy', lin)
