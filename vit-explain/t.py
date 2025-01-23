# opencv 读取图片 并将图片二值化 使用自适应二值化
import cv2
import numpy as np

# 读取图片
image = cv2.imread('input.png')

# 将图片转换为灰度图
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# 使用自适应二值化
# 参数1表示使用自适应阈值方法，参数2表示方法中使用14x14的窗口大小，参数3表示常数1
adaptive_threshold = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 3)
cv2.imwrite('adaptive_threshold1.jpg', adaptive_threshold)
adaptive_threshold = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 101, 3)
cv2.imshow('Adaptive Thresholding2', adaptive_threshold)
# 进行顶帽形态学操作
tophat = cv2.morphologyEx(adaptive_threshold, cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))
tophat = cv2.morphologyEx(tophat, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
cv2.imwrite('adaptive_threshold3.jpg', tophat)

cv2.imshow('Tophat', tophat)
# 进行反色
inverse = 255 - tophat
cv2.imshow('Inverse', inverse)
#保存
cv2.imwrite('inverse.jpg', inverse)
# 显示结果
cv2.imshow('Adaptive Thresholding', adaptive_threshold)

# 使用inverse 作为遮罩，处理image
masked = cv2.bitwise_and(image, image, mask=inverse)
cv2.imshow('Masked', masked)
cv2.imwrite('masked.jpg', masked)


mask_hist = cv2.calcHist([masked], [0], None, [256], [0, 256])
cv2.imshow('mask_hist', mask_hist)
cv2.imwrite('mask_hist.jpg', mask_hist)
# 对mask 进行直方图均衡化
masked = cv2.cvtColor(masked, cv2.COLOR_BGR2GRAY)
masked = cv2.equalizeHist(masked)

cv2.imshow('his_mask', masked)
cv2.imwrite('his_mask.jpg', masked)


# 保存
cv2.imwrite('adaptive_threshold.jpg', adaptive_threshold)

cv2.waitKey(0)
cv2.destroyAllWindows()