python vit_explain.py --image_path <image path> --head_fusion <mean, min or max> --discard_ratio <number between 0 and 1> --category_index <category_index>

python vit_explain.py --use_cuda True --image_path D:/share/vit/vit-explain/test/both.png --head_fusion mean --discard_ratio 0.9  --category_index 243 
python vit_explain.py  --image_path D:/share/vit/vit-explain/test/both.png --head_fusion mean --discard_ratio 0.9  --category_index 243 


python vit_explain.py --use_cuda True --image_path D:/share/vit/vit-explain/test/1.png --head_fusion mean --discard_ratio 0.9