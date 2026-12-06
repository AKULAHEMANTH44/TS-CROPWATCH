import pytest
from fastapi import HTTPException
import app as module

def request(data):
    return module.CropRequest(**data)
def valid_feature(n="1"):
 return {"type":"Feature","properties":{"district_name":"D","mandal_name":"M","village_name":"V","survey_number":n},"geometry":{"type":"Polygon","coordinates":[[[79,17],[79.1,17],[79.1,17.1],[79,17.1],[79,17]]]}}
def test_health(): assert module.health()["status"] == "ok"
def test_validation():
 with pytest.raises(Exception): request({})
def test_missing(monkeypatch):
 monkeypatch.setattr(module,'local_features',lambda:())
 with pytest.raises(HTTPException) as error: module.crop_data(request({"district_name":"D","mandal_name":"M","village_name":"V","survey_number":"1"}))
 assert error.value.status_code == 404
def test_success_and_no_satellite(monkeypatch):
 monkeypatch.setattr(module,'local_features',lambda:(valid_feature(),)); monkeypatch.setattr(module,'analyze_parcel',lambda g:{"available":False,"reason":"No scene"}); r=module.crop_data(request({"district_name":"D","mandal_name":"M","village_name":"V","survey_number":"1"})); assert not r['analysis']['available']
def test_ambiguous(monkeypatch):
 monkeypatch.setattr(module,'local_features',lambda:(valid_feature(),valid_feature()))
 with pytest.raises(HTTPException) as error: module.crop_data(request({"district_name":"D","mandal_name":"M","village_name":"V","survey_number":"1"}))
 assert error.value.status_code == 409
def test_earth_engine_failure(monkeypatch):
 monkeypatch.setattr(module,'earth_engine_configured',lambda:True); import sys; monkeypatch.setitem(sys.modules,'ee',None); assert not module.analyze_with_earth_engine(valid_feature()['geometry'])['available']
