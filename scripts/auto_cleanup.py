import bpy
import sys

def main():
    # Parse arguments passed after '--'
    argv = sys.argv
    try:
        idx = argv.index("--")
        args = argv[idx+1:]
    except ValueError:
        args = []

    if len(args) < 2:
        print("Usage: blender -b -P auto_cleanup.py -- <input_stl> <output_stl> [decimate_ratio]")
        sys.exit(1)

    input_path = args[0]
    output_path = args[1]
    ratio = float(args[2]) if len(args) > 2 else 0.1

    # Reset Blender scene to empty
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Import STL file
    print(f"Importing: {input_path}")
    bpy.ops.import_mesh.stl(filepath=input_path)
    
    # Get active object
    obj = bpy.context.active_object
    if not obj:
        print("Error: Failed to import STL.")
        sys.exit(1)

    # 1. Hollowing: Remove internal cavities (Extract outer shell)
    # Switch to edit mode to process mesh data
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    
    # Access mesh using bmesh module to analyze face areas
    import bmesh
    bm = bmesh.from_edit_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    
    if len(bm.faces) == 0:
        print("Error: No faces found in geometry.")
        sys.exit(1)
        
    # Find the face with the largest surface area (assumed to be on the outer shell)
    max_face = max(bm.faces, key=lambda f: f.calc_area())
    max_face.select = True
    
    # Update edit mesh and select linked geometry (selects entire outer shell)
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.mesh.select_linked()
    
    # Invert selection and delete everything else (internal organs, isolated scan noise)
    bpy.ops.mesh.select_all(action='INVERT')
    bpy.ops.mesh.delete(type='FACE')
    
    # Remove duplicate vertices
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles()
    
    # Fill remaining open holes to ensure water-tightness
    bpy.ops.mesh.fill_holes(sides=0)
    
    # Return to object mode
    bpy.ops.object.mode_set(mode='OBJECT')
    print("Removed internal structures and cleaned double vertices.")

    # 2. Decimation: Polygon reduction
    decimate_mod = obj.modifiers.new(name="Decimate", type='DECIMATE')
    decimate_mod.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=decimate_mod.name)
    print(f"Mesh decimated by ratio {ratio}. Remaining polygons: {len(obj.data.polygons)}")

    # 3. Scaling and Origin Alignment (Apply 5e-6 scale to convert raw μm scan to meters, target ~11.3mm body length)
    obj.scale = (5e-6, 5e-6, 5e-6)
    
    # Align origin of object to its geometry center
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    obj.location = (0, 0, 0)
    
    # Apply all transformations to freeze scale/rotation/location metrics
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    print("Scaled geometry to meters and centered origin at (0, 0, 0).")

    # Export cleaned STL
    bpy.ops.export_mesh.stl(filepath=output_path, use_selection=True)
    print(f"Successfully exported cleaned STL to: {output_path}")

if __name__ == "__main__":
    main()
KeepYourResponsesConcise = True
