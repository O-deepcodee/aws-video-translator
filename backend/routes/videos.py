from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from extensions import db, limiter
from models import Video
import boto3
import os
import uuid

videos_bp = Blueprint('videos', __name__)
s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

# Rate limit per user
@limiter.limit(lambda: current_app.config['RATE_LIMIT_DEFAULT'], key_func=lambda: get_jwt_identity())
@videos_bp.route('', methods=['POST'])
@jwt_required()
def upload_video():
    user = get_jwt_identity()
    if 'file' not in request.files:
        return jsonify({'error':'No file provided'}), 400
    file = request.files['file']
    filename = secure_filename(file.filename)
    video_id = str(uuid.uuid4())
    key = f"{user}/{video_id}/{filename}"
    
    # Initiate multipart upload
    resp = s3.create_multipart_upload(Bucket=current_app.config['S3_INPUT_BUCKET'], Key=key)
    upload_id = resp['UploadId']

    # Return upload details
    return jsonify({'video_id': video_id, 'upload_id': upload_id, 'key': key}), 200

@videos_bp.route('/<video_id>/status', methods=['GET'])
@jwt_required()
def check_status(video_id):
    video = Video.query.get(video_id)
    if not video:
        return jsonify({'error':'Not Found'}), 404
    return jsonify({'video_id':video.id,'status':video.status}),200

@videos_bp.route('/<video_id>/download', methods=['GET'])
@jwt_required()
def download_video(video_id):
    video = Video.query.get(video_id)
    if not video or not video.output_key:
        return jsonify({'error':'Unavailable'}),400
    presigned = s3.generate_presigned_url('get_object', Params={'Bucket': current_app.config['S3_OUTPUT_BUCKET'], 'Key': video.output_key}, ExpiresIn=3600)
    return jsonify({'download_url': presigned}),200
