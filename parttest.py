import argparse
import os
import random
import shutil
import zipfile
import sys
import tarfile
import gzip


parser = argparse.ArgumentParser(description='the data set is divided into training subset and test subset in a certain proportion')
parser.add_argument('--task', type=str, default='classification', help='dataset task type to be devided')
parser.add_argument('--ratio', type=float, default=0.7, help='ratio of training set after partition')
parser.add_argument('--path', type=str, default='/data/webdb/imageProTest/test_image/test_individual')
parser.add_argument('--temp_path', type=str, default='/data/webdb/imageProTest/testimages/temp')
parser.add_argument('--target_path', type=str, default='/data/webdb/imageProTest/datapartition/target_image')
parser.add_argument('--target_train', type=str, default='/data/webdb/imageProTest/datapartition/target_image/train')
parser.add_argument('--target_test', type=str, default='/data/webdb/imageProTest/datapartition/target_image/test')
parser.add_argument('--archive_name', type=str, default='/data/webdb/imageProTest/datapartition/parted_image/archive_partedimgs.zip')

args = parser.parse_args()
tasks = ['classification', 'detection']
task = args.task
ratio = args.ratio
pic_postfix = ['jpg', 'jpeg', 'png', 'PNG', 'JPG', 'tif']
com_postfix = ['zip', 'tar', 'tar.gz', 'gz']

def classification(folder_path):
    for root, dirs, files in os.walk(folder_path):
        if not dirs:  
            random.shuffle(files)  
            train_num = int(len(files) * ratio)  
            for i, file_name in enumerate(files):
                if file_name.split('.')[-1] in pic_postfix:
                    src_file_path = os.path.join(root, file_name)
                    if i < train_num:  
                        dst_file_path = os.path.join(args.target_train, os.path.basename(root), file_name)
                        os.makedirs(os.path.dirname(dst_file_path), exist_ok=True)  
                        shutil.copy(src_file_path, dst_file_path)
                    else:  
                        dst_file_path = os.path.join(args.target_test, os.path.basename(root), file_name)
                        os.makedirs(os.path.dirname(dst_file_path), exist_ok=True)  
                        shutil.copy(src_file_path, dst_file_path)
                else:
                    print("Wrong image format!!!")

def detection(folder_path):
    image_files = [os.path.join(root, name) for root, dirs, files in os.walk(folder_path) for name in files if name.split('.')[-1] in pic_postfix]
    random.shuffle(image_files)
    split_index = int(ratio * len(image_files))
    train_index = image_files[:split_index]
    test_index = image_files[split_index:]
    for filename in train_index:
        shutil.move(os.path.join(folder_path, filename), args.target_train)
        
    for filename in test_index:
        shutil.move(os.path.join(folder_path, filename), args.target_test)

# def extractzip(zipfile1):
#     with zipfile.ZipFile(zipfile1, 'r') as archive:
#               archive.extractall(args.temp_path)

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

def zip_parted(target_path):
    with zipfile.ZipFile(args.archive_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(target_path):
            for file_name in files:
                file_path = os.path.join(root, file_name)
                zipf.write(file_path, arcname=os.path.relpath(file_path, target_path))

def clear_temp(temp_path):
    for root, dirs, files in os.walk(temp_path):
        for file in files:
            os.remove(os.path.join(root, file))

def part_images_in_folder(path):
    for filename in os.listdir(path):
        if filename.split('.')[-1] in com_postfix:
            zipfile1 = os.path.join(path, filename)
            extract_compressed_file(zipfile1, args.temp_path)
            if task in tasks:
                if task == tasks[0]:
                    classification(args.temp_path)
                else:
                    detection(args.temp_path)
            else:
                print("Wrong argument!!!")
                sys.exit()
            zip_parted(args.target_path)
           # clear_temp(args.temp_path)
           # clear_temp(args.target_path)
        else:
            print("The format of the uploaded file is incorrect!!!")

if __name__ == '__main__':
    if ratio <= 0 or ratio >= 1:
        print ("wrong ratio!!!")
        sys.exit()
    part_images_in_folder(args.path)
