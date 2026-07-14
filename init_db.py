from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import AIModel, ModelMetric, User
from app.utils.security import hash_password

MODEL_SEED = [
("RESIDUAL_CNN","Residual Custom CNN","Baseline","Residual Custom CNN",84.24,80.61,0.76,None),
("CUSTOM_CNN","Custom CNN","Baseline","Custom CNN",82.42,80.61,0.76,None),
("MULTISCALE_CNN","Multi-Scale CNN","Baseline","Multi-Scale CNN",81.21,80.00,0.75,None),
("DILATED_CNN","Dilated CNN","Baseline","Dilated CNN",84.24,79.39,0.78,None),
("CUSTOM_DEEP_CNN","Custom Deep CNN","Baseline","Custom Deep CNN",83.03,78.00,0.73,None),
("RESNET50","ResNet50","Pretrained","ResNet50 Transfer Learning Model",90.91,89.09,0.89,None),
("DENSENET121","DenseNet121","Pretrained","DenseNet121 Transfer Learning Model",87.88,89.09,0.89,None),
("XCEPTION","Xception","Pretrained","Xception Transfer Learning Model",88.48,88.48,0.88,None),
("MOBILENETV2","MobileNetV2","Pretrained","MobileNetV2 Transfer Learning Model",90.30,87.88,0.88,None),
("EFFICIENTNET_B3","EfficientNet-B3","Pretrained","EfficientNet-B3 Transfer Learning Model",84.24,87.88,0.88,None),
("IV3MNV2","IV3MNV2","Hybrid","InceptionV3 + MobileNetV2 Hybrid Feature-Fusion Model",93.33,93.33,0.93,"iv3mnv2.keras"),
("DNRN","DNRN","Hybrid","DenseNet121 + ResNet50",90.91,90.91,0.91,"dnrn.keras"),
("RESA","RESA","Hybrid","ResNet50 + SEBlock Attention",91.52,89.09,0.90,"resa.keras"),
("DDA","DDA","Hybrid","DenseNet121 + Dual Attention",86.67,89.00,0.89,"dda.keras"),
("ENMNV3","ENMNV3","Hybrid","EfficientNetB0 + MobileNetV3Large",84.24,89.00,0.88,"enmnv3.keras")]
METRICS={
"IV3MNV2":[("Benign",.73,.61,.67,.955,18),("Malignant",1,1,1,1,85),("Normal",.89,.94,.91,.981,62)],
"DNRN":[("Benign",.71,.56,.62,None,18),("Malignant",1,.93,.96,None,85),("Normal",.85,.98,.91,None,62)],
"RESA":[("Benign",.59,.72,.65,.920,18),("Malignant",1,.89,.94,.999,85),("Normal",.87,.94,.90,.977,62)],
"DDA":[("Benign",.57,.44,.50,.872,18),("Malignant",1,.93,.96,.999,85),("Normal",.83,.97,.90,.962,62)],
"ENMNV3":[("Benign",.62,.28,.38,.901,18),("Malignant",.99,.99,.99,.999,85),("Normal",.81,.94,.87,.959,62)],
"RESNET50":[("Benign",.67,.67,.67,None,18),("Malignant",1,.88,.94,None,85),("Normal",.83,.97,.90,None,62)],
"DENSENET121":[("Benign",.60,.50,.55,None,18),("Malignant",1,.91,.95,None,85),("Normal",.84,.98,.90,None,62)],
"XCEPTION":[("Benign",.58,.39,.47,None,18),("Malignant",1,.94,.97,None,85),("Normal",.81,.95,.87,None,62)],
"MOBILENETV2":[("Benign",.67,.56,.61,None,18),("Malignant",1,.91,.95,None,85),("Normal",.79,.94,.86,None,62)],
"EFFICIENTNET_B3":[("Benign",.54,.72,.62,None,18),("Malignant",1,.94,.97,None,85),("Normal",.85,.84,.85,None,62)],
"RESIDUAL_CNN":[("Benign",0,0,0,None,18),("Malignant",.86,.95,.91,None,85),("Normal",.73,.84,.78,None,62)],
"DILATED_CNN":[("Benign",.27,.17,.21,None,18),("Malignant",.91,.93,.92,None,85),("Normal",.73,.79,.76,None,62)],
"MULTISCALE_CNN":[("Benign",0,0,0,None,18),("Malignant",.84,.95,.90,None,85),("Normal",.74,.82,.78,None,62)],
"CUSTOM_CNN":[("Benign",0,0,0,None,18),("Malignant",.88,.94,.91,None,85),("Normal",.72,.85,.78,None,62)],
"CUSTOM_DEEP_CNN":[("Benign",0,0,0,None,18),("Malignant",.81,.96,.88,None,85),("Normal",.73,.76,.75,None,62)]}

def main():
    Base.metadata.create_all(engine); db=SessionLocal()
    try:
        if not db.scalar(select(User).where(User.email=="admin@lungai.com")):
            db.add(User(name="System Administrator",email="admin@lungai.com",password_hash=hash_password("Admin@123"),role="admin",status="active"));db.commit()
        existing={m.model_code:m for m in db.scalars(select(AIModel)).all()}
        for code,name,cat,arch,val,test,wf1,file_name in MODEL_SEED:
            if code not in existing:
                m=AIModel(model_code=code,model_name=name,model_category=cat,architecture=arch,model_file=file_name,input_width=299 if code=="IV3MNV2" else 224,input_height=299 if code=="IV3MNV2" else 224,validation_accuracy=val,test_accuracy=test,weighted_f1=wf1,preprocessing="embedded",output_is_logits=False,status="active",is_default=code=="IV3MNV2");db.add(m);db.commit();db.refresh(m);existing[code]=m
        for code,rows in METRICS.items():
            if not existing[code].metrics:
                for cls,pre,rec,f1,auc,support in rows: db.add(ModelMetric(ai_model_id=existing[code].id,class_name=cls,precision_score=pre,recall_score=rec,f1_score=f1,auc_score=auc,support_count=support))
        db.commit();print("Database initialized. Admin: admin@lungai.com / Admin@123")
    finally: db.close()
if __name__=="__main__": main()
