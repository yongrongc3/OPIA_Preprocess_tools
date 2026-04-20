import argparse
import cv2
import os
import zipfile
import tarfile
import gzip
import shutil


parser = argparse.ArgumentParser(description='Automatically identifying the type of image noise and adopting an appropriate denoising method')
parser.add_argument('--path', type=str, default='/data/webdb/imageProTest/test_image/test_individual')
parser.add_argument('--temp_path', type=str, default='/data/webdb/imageProTest/testimages/temp')
parser.add_argument('--target_path', type=str, default='/data/webdb/imageProTest/imagedenoise/denoised_image')
parser.add_argument('--archive_name', type=str, default='archive_denoisedimgs.zip')

args = parser.parse_args()

pic_postfix = ['jpg', 'jpeg', 'png', 'PNG', 'JPG', 'tif']
com_postfix = ['zip', 'tar', 'tar.gz', 'gz']

def save_flipped(denoised_img, filename):
    new_filename = 'denoised_' + filename
    new_image_path = os.path.join(args.target_path, new_filename)
    cv2.imwrite(new_image_path, denoised_img)

def denoise_image(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            image_path = os.path.join(folder_path, filename)
            img = cv2.imread(image_path)
            blurred = cv2.GaussianBlur(img, (3, 3), 0)
            diff = cv2.absdiff(img, blurred)
            edge_thresh = 4
            _, edges = cv2.threshold(diff, edge_thresh, 255, cv2.THRESH_BINARY)
            edges = cv2.cvtColor(edges, cv2.COLOR_BGR2GRAY)
            non_zero = cv2.countNonZero(edges)
            height, width, _ = img.shape
            noise_ratio = non_zero / (height * width)
            print(f'noise_ratio=', noise_ratio)
            if noise_ratio < 0.03:
                print("Image noise ratio is small, no denoising")
                continue 
            img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            var = cv2.meanStdDev(img_gray)[1][0][0] ** 2
            print(f'var=', var)
            if var < 10:  
                denoised_img = cv2.fastNlMeansDenoising(img, None, 5, 5, 7)  
                save_flipped(denoised_img, filename)
            elif noise_ratio > 0.05:  
                denoised_img = cv2.medianBlur(img, 3) 
                save_flipped(denoised_img, filename)
            else:  
                denoised_img = cv2.GaussianBlur(img, (3, 3), 0)  
                save_flipped(denoised_img, filename)
        else:
            print("wrong image format!!!")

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

def zip_denoised(target_path):
    with zipfile.ZipFile(os.path.join(target_path, args.archive_name), "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in os.listdir(target_path):
          if filename.startswith("denoised_"):
            file_path = os.path.join(target_path, filename)
            zf.write(file_path, arcname=filename)
    for flipname in os.listdir(target_path):
        if flipname.startswith("denoised_"):
            os.remove(os.path.join(target_path, flipname))

def clear_temp(temp_path):
    for root, dirs, files in os.walk(temp_path):
        for file in files:
            os.remove(os.path.join(root, file))

def denoise_images_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if filename.split('.')[-1] in pic_postfix:
            denoise_image(folder_path)
            zip_denoised(args.target_path)
        elif filename.endswith('.zip'):
            zipfile1 = os.path.join(folder_path, filename)
            extract_compressed_file(zipfile1, args.temp_path)
            denoise_image(args.temp_path)
            zip_denoised(args.target_path)
            clear_temp(args.temp_path)
        else:
            print("The format of the uploaded file is incorrect!!!")

if __name__ == '__main__':
    denoise_images_in_folder(args.path)         
