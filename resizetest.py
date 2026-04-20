import argparse
from PIL import Image
import os
import zipfile
import tarfile
import gzip
import shutil

parser = argparse.ArgumentParser(description='Resize images with specified size')
parser.add_argument('--resize_height', type=int, default=800, help='height of the resized image')
parser.add_argument('--resize_width', type=int, default=600, help='width of the resized image')
parser.add_argument('--path', type=str, default='/data/webdb/imageProTest/test_image/test_individual')
parser.add_argument('--temp_path', type=str, default='/data/webdb/imageProTest/testimages/temp')
parser.add_argument('--target_path', type=str, default='/data/webdb/imageProTest/imageresize/resized_image')
parser.add_argument('--archive_name', type=str, default='archive_resizedimgs.zip')

args = parser.parse_args()

resize_size = (args.resize_height, args.resize_width)
pic_postfix = ['jpg', 'jpeg', 'png', 'PNG', 'JPG', 'tif']
com_postfix = ['zip', 'tar', 'tar.gz', 'gz']

def resize_image(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            image_path = os.path.join(folder_path, filename)
            image = Image.open(image_path)
            souwidth, souheight = image.size
            if resize_size[1] > souwidth or resize_size[0] > souheight:
                print("Wrong argument(resize size)!!!")
            else:
                resized_image = image.resize((resize_size[1], resize_size[0]))
                new_filename = 'resized_' + filename
                new_image_path = os.path.join(args.target_path, new_filename)
                resized_image.save(new_image_path)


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

def zip_resized(target_path):
    with zipfile.ZipFile(os.path.join(target_path, args.archive_name), "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in os.listdir(target_path):
          if filename.startswith("resized_"):
            file_path = os.path.join(target_path, filename)
            zf.write(file_path, arcname=filename)
    for resizename in os.listdir(target_path):
        if resizename.startswith("resized_"):
            os.remove(os.path.join(target_path,resizename))

def clear_temp(temp_path):
    for root, dirs, files in os.walk(temp_path):
        for file in files:
            os.remove(os.path.join(root, file))

def resize_images_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            resize_image(folder_path)
            zip_resized(args.target_path)
        elif filename.split('.')[-1] in com_postfix:
            zipfile1 = os.path.join(folder_path, filename)
            extract_compressed_file(zipfile1, args.temp_path)
            resize_image(args.temp_path)
            zip_resized(args.target_path)
            clear_temp(args.temp_path)
        else:
            print("The format of the uploaded file is incorrect!!!")

if __name__ == '__main__':
    resize_images_in_folder(args.path)         
