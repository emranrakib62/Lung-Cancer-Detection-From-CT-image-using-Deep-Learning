from types import SimpleNamespace
from PIL import Image
from app.ai.preprocessing import preprocess_image

def test_image_preprocessing(tmp_path):
    p=tmp_path/"scan.png";Image.new("RGB",(100,100)).save(p)
    m=SimpleNamespace(input_width=224,input_height=224,preprocessing="scale_0_1")
    assert preprocess_image(str(p),m).shape==(1,224,224,3)
