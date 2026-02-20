import os
import boto3
import json
import logging
from datetime import datetime
from botocore.exceptions import ClientError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

eks = boto3.client('eks')
dynamodb = boto3.resource('dynamodb')
secrets_client = boto3.client('secretsmanager')
ses_client = boto3.client('ses')
table = dynamodb.Table(os.environ.get('STATE_TABLE'))

_cached_secrets = None

def get_app_secrets():
    global _cached_secrets
    if _cached_secrets: return _cached_secrets
    secret_name = os.environ.get('SECRET_NAME', 'eks-upgrade-watcher/config')
    try:
        response = secrets_client.get_secret_value(SecretId=secret_name)
        _cached_secrets = json.loads(response['SecretString'])
        return _cached_secrets
    except Exception as e:
        logger.error(f"Could not retrieve secrets: {e}")
        return {}

def get_latest_eks_version():
    try:
        response = eks.describe_cluster_versions(status='AVAILABLE')
        versions = [v['version'] for v in response.get('clusterVersions', [])]
        return max(versions) if versions else None
    except Exception as e:
        logger.error(f"Error fetching EKS versions: {e}")
        return None

def send_announcement_email(version, wiki_url):
    secrets = get_app_secrets()
    sender = secrets.get('SES_EMAIL_IDENTITY')
    recipient = secrets.get('TEAM_EMAIL_DISTRO')
    if not sender or not recipient: return
    try:
        ses_client.send_email(
            Source=sender,
            Destination={'ToAddresses': [recipient]},
            Message={
                'Subject': {'Data': f"🚀 New EKS Version Detected: {version}"},
                'Body': {'Text': {'Data': f"New EKS version {version} is out.\n\nWiki: {wiki_url}"}}
            }
        )
    except Exception as e: logger.error(f"Email failed: {e}")

def handler(event, context):
    latest_version = get_latest_eks_version()
    if not latest_version: return
    state = table.get_item(Key={'pk': 'eks_version_state'}).get('Item')
    if state and state.get('latest_version') == latest_version: return

    wiki_url = f"https://wiki.internal/eks/{latest_version}"
    send_announcement_email(latest_version, wiki_url)

    table.put_item(Item={
        'pk': 'eks_version_state',
        'latest_version': latest_version,
        'updated_at': datetime.now().isoformat()
    })
    return {"status": "success", "version": latest_version}

if __name__ == '__main__': handler(None, None)