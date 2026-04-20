import argparse
import cv2
import os
import zipfile
import tarfile
import gzip
import shutil
import os

parser = argparse.ArgumentParser(description='Rotate the image to the target direction')
parser.add_argument('--rotate_angle', type=int, default=0, help='the angle of rotation')
parser.add_argument('--flip_direction', type=str, default=None, help='the direction of flipped')
parser.add_argument('--path', type=str, default='/data/webdb/imageProTest/test_image/test_individual')
parser.add_argument('--temp_path', type=str, default='/data/webdb/imageProTest/testimages/temp')
parser.add_argument('--target_path', type=str, default='/data/webdb/imageProTest/imageflip/flipped_image')
parser.add_argument('--archive_name', type=str, default='archive_flippedimgs.zip')

args = parser.parse_args()

pic_postfix = ['jpg', 'jpeg', 'png', 'PNG', 'JPG', 'tif']
flip_direction = ['vertical', 'horizontal']
com_postfix = ['zip', 'tar', 'tar.gz', 'gz']
angle = args.rotate_angle
# print(f'angle:', angle)
# print(args.flip_direction)

def save_flipped(flipped_img, filename):
    new_filename = 'flipped_' + filename
    new_image_path = os.path.join(args.target_path, new_filename)
    cv2.imwrite(new_image_path, flipped_img)

def flip_image(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            image_path = os.path.join(folder_path, filename)
            image = cv2.imread(image_path)
            rows, cols = image.shape[:2]
            if angle >=0 and angle <=360:
                if args.flip_direction == None:
                    M = cv2.getRotationMatrix2D((cols/2, rows/2), angle, 1)
                    flipped_img = cv2.warpAffine(image, M, (cols, rows))
                    save_flipped(flipped_img, filename)
                elif args.flip_direction.lower() in flip_direction :
                    if args.flip_direction == flip_direction[0]:
                        # print(f'flip_direction', args.flip_direction)
                        M = cv2.getRotationMatrix2D((cols/2, rows/2), angle, 1)
                        rotate_img = cv2.warpAffine(image, M, (cols, rows))
                        flipped_img = cv2.flip(rotate_img, 0)
                        save_flipped(flipped_img, filename)
                        # print("****rotate flip")
                    elif args.flip_direction == flip_direction[1]:
                        # print(f'flip_direction', args.flip_direction)
                        M = cv2.getRotationMatrix2D((cols/2, rows/2), angle, 1)
                        rotate_img = cv2.warpAffine(image, M, (cols, rows))
                        flipped_img = cv2.flip(rotate_img, 1)
                        save_flipped(flipped_img, filename) 
                        # print("****rotate flip——horizontal") 
                    else:
                        print("Wrong argument!!!")
                else:
                    print("Wrong argument!!!")
            elif angle == None and args.rotate_angleargs.flip_direction.lower() in flip_direction :
                    if args.flip_direction == flip_direction[0]:
                        flipped_img = cv2.flip(rotate_img, 0)
                        save_flipped(flipped_img, filename)
                    elif args.flip_direction == flip_direction[1]:
                        flipped_img = cv2.flip(image, 1)
                        save_flipped(flipped_img, filename)
                    else:
                        print("Wrong argument!!!")
            else:
                print("Wrong argument!!!")
        else:
            print("The format of the image file is incorrect!!!")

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

def zip_flipped(target_path):
    with zipfile.ZipFile(os.path.join(target_path, args.archive_name), "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in os.listdir(target_path):
          if filename.startswith("flipped_"):
            file_path = os.path.join(target_path, filename)
            zf.write(file_path, arcname=filename)
    for flipname in os.listdir(target_path):
        if flipname.startswith("flipped_"):
            os.remove(os.path.join(target_path, flipname))

def clear_temp(temp_path):
    for root, dirs, files in os.walk(temp_path):
        for file in files:
            os.remove(os.path.join(root, file))

def flip_images_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            flip_image(folder_path)
            zip_flipped(args.target_path)
        elif filename.split('.')[-1] in com_postfix:
            zipfile1 = os.path.join(folder_path, filename)
            extract_compressed_file(zipfile1, args.temp_path)
            flip_image(args.temp_path)
            zip_flipped(args.target_path)
            clear_temp(args.temp_path)
        else:
            print("The format of the uploaded file is incorrect!!!")

if __name__ == '__main__':
    flip_images_in_folder(args.path)         
