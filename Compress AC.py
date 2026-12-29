import os
from pathlib import Path
from texfury import Texture, BCFormat


def process_and_mirror_skins_windows(source_dir, output_dir, scale_percent=25):
    source_path = Path(source_dir)
    target_base_path = Path(output_dir)

    if not source_path.exists():
        print(f"Error: The source folder '{source_dir}' could not be found.")
        return

    target_base_path.mkdir(parents=True, exist_ok=True)

    print("Starting Windows execution queue...")
    print(f"Source (.dds files): {source_path}")
    print(f"Output (resized BC7 files): {target_base_path}\n" + "=" * 60)

    # Walk through all folders and subfolders systematically
    for root, dirs, files in os.walk(source_path):
        current_source_dir = Path(root)

        # Find all .dds files in the current folder
        dds_files = [f for f in files if f.lower().endswith(".dds")]

        # Skip creating empty mirrored folders if no .dds files are present
        if not dds_files:
            continue

        # Mirror the relative folder path so same-named files never overwrite each other
        relative_path = current_source_dir.relative_to(source_path)
        current_target_dir = target_base_path / relative_path
        current_target_dir.mkdir(parents=True, exist_ok=True)

        print(f"\nProcessing Folder: {relative_path if str(relative_path) != '.' else source_path.name}")
        print(f"   Found {len(dds_files)} '.dds' file(s). Processing...")
        print("-" * 50)

        for filename in dds_files:
            file_src_path = current_source_dir / filename
            file_dest_path = current_target_dir / filename

            try:
                # Read original texture dimensions
                tex = Texture.from_image(str(file_src_path))
                orig_width, orig_height = tex.width, tex.height

                # Calculate scaled dimensions and snap to multiples of 4 for BC7
                new_width = max(4, (int(orig_width * (scale_percent / 100)) // 4) * 4)
                new_height = max(4, (int(orig_height * (scale_percent / 100)) // 4) * 4)

                # Downscale, generate mipmaps, and compress to BC7
                compressed_tex = Texture.from_image(
                    str(file_src_path),
                    format=BCFormat.BC7,
                    quality=0.8,
                    generate_mipmaps=True,
                    resize=(new_width, new_height),
                )

                # Save to the mirrored output folder
                compressed_tex.save_dds(str(file_dest_path))
                print(f"   [BC7] {filename} ({orig_width}x{orig_height} -> {new_width}x{new_height})")

            except Exception as e:
                print(f"   Error processing {filename}: {e}")

    print("\n" + "=" * 60)
    print(f"Execution queue finished! Compressed files saved to: {target_base_path}")


if __name__ == "__main__":
    # 1. SOURCE FOLDER (where your .dds files and subfolders are):
    # Replace the path below with your Windows folder path.
    # Example: r"C:\Games\AssettoCorsa\content\cars\my_car\skins"
    source_dds_folder = r"PUT_SOURCE_DDS_FOLDER_PATH_HERE"

    # 2. OUTPUT FOLDER (where the mirrored subfolders and resized .dds files go):
    # Replace the path below with where you want the processed files saved.
    # Example: r"C:\Users\YourName\Desktop\Resized Skins"
    output_resized_folder = r"PUT_OUTPUT_FOLDER_PATH_HERE"

    # 3. SCALE PERCENTAGE (e.g., 25 for 25% of original width/height):
    target_scale_percent = 25

    process_and_mirror_skins_windows(
        source_dir=source_dds_folder,
        output_dir=output_resized_folder,
        scale_percent=target_scale_percent,
    )
