
python main.py --eval --resume https://dl.fbaipublicfiles.com/deit/deit_base_patch16_224-b5f2ef4d.pth --data-path D:/share/vit/deit/Data/

CUDA_LAUNCH_BLOCKING=1 

python -m torch.distributed.launch --nproc_per_node=4 --use_env main.py --model deit_small_patch16_224 --batch-size 256 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out
python -m torch.distributed.run --use_env --nproc_per_node=4 main.py --model deit_small_patch16_224 --batch-size 256 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out


python -m torch.distributed.launch --nproc_per_node=1 --use_env main.py --model deit_tiny_patch16_224 --batch-size 256 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out
python -m torch.distributed.launch --nproc_per_node=1 --use_env main.py --model deit_small_patch16_224 --batch-size 128 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out
python -m torch.distributed.launch --nproc_per_node=1 --use_env main.py --model deit_tiny_patch16_224 --batch-size 128 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out

## 
python -m torch.distributed.launch --nproc_per_node=1 --use_env main.py --model deit_small_patch16_224 --batch-size 128 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out

python -m torch.distributed.launch --nproc_per_node=1 --use_env main.py --model deit_tiny_patch16_224 --batch-size 128 --data-path D:/share/vit/deit/Data/ --output_dir D:/share/vit/deit/out


set HTTP_PROXY=http://127.0.0.1:17890
set HTTPS_PROXY=http://127.0.0.1:17890
python -m jupyter notebook D:\share\vit\vit-explain