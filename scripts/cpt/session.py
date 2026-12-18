"""OpenAI Codex test fixture. Run inside the disposable browser-test container only."""
import json,sys,os
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from app.config import DevelopmentConfig as Config
assert os.getenv('CPT_FIXTURE')=='yes'
Config.SQLALCHEMY_DATABASE_URI='sqlite:////tmp/reference.db'
Config.UPLOAD_FOLDER='/tmp/uploads'
Config.ADMIN_PASSWORD=os.urandom(16).hex()
from app import create_app,db
from app.models.neighborhood import Neighborhood
from app.models.user import User
from app.models.operations import VolunteerTask,HouseholdPreparedness,HazardReport
from app.models.event import Event
app=create_app()
app.config.update(TESTING=True)
with app.app_context():
 nid=Neighborhood.query.first().id
 user=User(email='test@example.test',display_name='Synthetic',role='resident',password_hash='unused',neighborhood_id=nid)
 user.generate_token()
 db.session.add(user);db.session.flush()
 db.session.add(HouseholdPreparedness(user_id=user.id,household_size=4,items={'flashlight':True,'batteries':True,'first_aid':True}))
 db.session.add(HazardReport(user_id=user.id,category='tree',neighborhood_id=nid,location='Example',description='Fixture'))
 db.session.add(VolunteerTask(title='Example shift',starts_at=datetime.utcnow()+timedelta(days=2),capacity=2,created_by=user.id,neighborhood_id=nid))
 now=datetime.now(ZoneInfo('America/Los_Angeles')).replace(tzinfo=None)
 db.session.add(Event(title='Practice event',location='Example hall',date=now.replace(hour=23,minute=59,second=59)))
 db.session.commit()
 print('JSON '+json.dumps(dict(token=user.auth_token,user=user.to_dict())),flush=True)
for line in sys.stdin:
 req=json.loads(line)
 res=app.test_client().open(**req)
 print('JSON '+json.dumps([res.status_code,res.get_json(silent=True)]),flush=True)
