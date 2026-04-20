import argparse
from PIL import Image
import os
import zipfile
import tarfile
import gzip
import shutil


parser = argparse.ArgumentParser(description='Crop images with specified size and center')
parser.add_argument('--crop_height', type=int, default=800, help='height of the cropped image')
parser.add_argument('--crop_width', type=int, default=600, help='width of the cropped image')
parser.add_argument('--center_x', type=int, default=None, help='center_x coordinate of the crop center(optional)')
parser.add_argument('--center_y', type=int, default=None, help='center_y coordinate of the crop center(optional)')
parser.add_argument('--path', type=str, default='/data/webdb/imageProTest/test_image/test_individual')
parser.add_argument('--temp_path', type=str, default='/data/webdb/imageProTest/testimages/temp')
parser.add_argument('--target_path', type=str, default='/data/webdb/imageProTest/imagecrop/cropped_image')
parser.add_argument('--archive_name', type=str, default='archive_croppedimgs.zip')

args = parser.parse_args()

crop_size = (args.crop_height, args.crop_width)
pic_postfix = ['jpg', 'jpeg', 'png', 'PNG', 'JPG', 'tif']
com_postfix = ['zip', 'tar', 'tar.gz', 'gz']

def crop_image(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            image_path = os.path.join(folder_path, filename)
            image = Image.open(image_path)
            souwidth, souheight = image.size
            if args.center_x and args.center_y:
                center_x, center_y = args.center_x, args.center_y
            else:
                center_x, center_y = souwidth // 2, souheight // 2
            if crop_size[1] > souwidth and crop_size[0] > souheight:
                print("Wrong argument(crop size)!!!")
            elif center_x < 0 or center_x >= souwidth or center_y < 0 or center_y >= souheight:
                print("Wrong argument(crop center)!!!")
            else:
                crop_size[1] <= souwidth and crop_size[0] <= souheight
                left = center_x - crop_size[0] // 2
                top = center_y - crop_size[1] // 2
                right = center_x + crop_size[0] // 2
                bottom = center_y + crop_size[1] // 2
                cropped_image = image.crop((left, top, right, bottom))
                new_filename = 'cropped_' + filename
                new_image_path = os.path.join(args.target_path, new_filename)
                cropped_image.save(new_image_path)

def extract_compressed_file(source_file, destination_dir):
    if source_file.endswith('.zip'):
        with zipfile.ZipFile(source_file, 'r') as zip_ref:
            zip_ref.extractall(destination_dir)
    elif source_file.endswith('.tar'):
        with tarfile.open(source_file, 'r') as tar_ref:
            tar_ref.extractall(destination_dir)
    elif source_file.endswith('.tar.gz') or source_file.endswith('.tgz'):
        with tarfile.open(source_file, 'r:gz') as tar_ref:
            tar_ref.extractall(destination_dir)
    elif source_file.endswith('.gz'):
        destination_file = source_file[:-3]  
        with gzip.open(source_file, 'rb') as f_in, open(destination_file, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)
    else:
        print('Unsupported compressed package files')


# def extractzip(zipfile1):
#     with zipfile.ZipFile(zipfile1, 'r') as archive:
#               archive.extractall(args.temp_path)

# def decompress_gz(gzfile1):
#     with gzip.open(gzfile1, 'rb') as f_in, open(args.temp_path, 'wb') as f_out:
#         f_out.write(f_in.read())

# def decompress_tgz(tgzfile):
#     with tarfile.open(tgzfile, 'r:gz') as tar:
#         tar.extractall(args.temp_path)

def zip_cropped(target_path):
    with zipfile.ZipFile(os.path.join(target_path, args.archive_name), "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in os.listdir(target_path):
          if filename.startswith("cropped_"):
            file_path = os.path.join(target_path, filename)
            zf.write(file_path, arcname=filename)
    for cropname in os.listdir(target_path):
        if cropname.startswith("cropped_"):
            os.remove(os.path.join(target_path,cropname))
    # shutil.move(os.path.join(temp_path, args.archive_name), args.target_path)

def clear_temp(temp_path):
    for root, dirs, files in os.walk(temp_path):
        for file in files:
            os.remove(os.path.join(root, file))

def crop_images_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            crop_image(folder_path)
            zip_cropped(args.target_path)
        elif filename.split('.')[-1] in com_postfix:
            compile = os.path.join(folder_path, filename)
            extract_compressed_file(compile, args.temp_path)
            crop_image(args.temp_path)
            zip_cropped(args.target_path)
            clear_temp(args.temp_path)   
        else:
            print("The format of the uploaded file is incorrect!!!")

if __name__ == '__main__':
    crop_images_in_folder(args.path)         
