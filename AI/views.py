import io
import base64
import numpy as np
from PIL import Image
from django.core.files.uploadedfile import InMemoryUploadedFile
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
import torch
import torch.nn.functional as F
import timm
from torchvision import transforms
from pytorch_grad_cam import GradCAMPlusPlus
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from drf_spectacular.utils import extend_schema, OpenApiResponse,extend_schema_view
from rest_framework.authentication import BaseAuthentication
from rest_framework.decorators import api_view, parser_classes,authentication_classes,permission_classes
from Authentication.authentication import APIKeyAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
# Create your views here.



class ImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()

class MRIPredictionSerializer(serializers.Serializer):
    predicted_class = serializers.CharField()
    probability = serializers.FloatField()
    heatmap_base64 = serializers.CharField()



NUM_CLASSES = 4
IMG_SIZE = 224
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = timm.create_model('xception', pretrained=False, num_classes=NUM_CLASSES)
model.to(device)

state_dict = torch.load('brain_model.pth', map_location=device)
model.load_state_dict(state_dict)

model.eval()


transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
])



@extend_schema(
    request=ImageUploadSerializer,
    responses={200: MRIPredictionSerializer},
)
@api_view(['POST'])
@authentication_classes([APIKeyAuthentication])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def MRIPredictionView(request):
    serializer = ImageUploadSerializer(data=request.data)
    if serializer.is_valid():

        img_file = serializer.validated_data['image']

        image = Image.open(img_file).convert('RGB')

        
        input_tensor = transform(image).unsqueeze(0).to(device)

        with torch.no_grad():
            output = model(input_tensor)
            probs = F.softmax(output, dim=1)
            prob_value, pred_class_idx = torch.max(probs, dim=1)

        predicted_class = ['glioma', 'meningioma', 'notumor', 'pituitary'][pred_class_idx.item()]
        predicted_prob = prob_value.item() 

        target_layers = [model.conv4.conv1] 
        cam = GradCAMPlusPlus(model=model, target_layers=target_layers)
        targets = [ClassifierOutputTarget(pred_class_idx.item())]

        grayscale_cam = cam(input_tensor=input_tensor, targets=targets)[0]

        rgb_img = np.array(image.resize((IMG_SIZE, IMG_SIZE))) / 255.0
        visualization = show_cam_on_image(rgb_img, grayscale_cam, use_rgb=True)

        heatmap_img = Image.fromarray(visualization)
        buffered = io.BytesIO()
        heatmap_img.save(buffered, format="PNG")
        heatmap_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

        response_data = {
            'predicted_class': predicted_class,
            'probability': predicted_prob,
            'heatmap_base64': heatmap_base64,
        }

        out_serializer = MRIPredictionSerializer(response_data)
        return Response(out_serializer.data, status=status.HTTP_200_OK)

    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)