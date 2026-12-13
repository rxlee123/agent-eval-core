import pytest,json
from agent_eval_core.cli import STARTER,read,evaluate,main

@pytest.mark.parametrize('case',read(STARTER)['cases'],ids=lambda c:c['id'])
def test_sequence(case):
    assert evaluate({'cases':[case]})['passed']==1
    assert evaluate({'cases':[case]},{case['id']:case['actual']+['retry']})['passed']==0

@pytest.mark.parametrize('seq',[None,1,False,{},'a',[''],['  '],[1],['a',None]])
def test_bad_sequence(seq):
    with pytest.raises(ValueError): evaluate({'cases':[dict(id='case',expect=[],actual=seq)]})

@pytest.mark.parametrize('actual,expected', [(['a','b'],1),(['b','a'],0),(['a'],0),([],0),(['a','a','b'],0)])
def test_order(actual,expected):
    assert evaluate({'cases':[dict(id='demo',expect=['a','b'],actual=actual)]})['passed']==expected


def test_duplicate():
    suite=read(STARTER); suite['cases']*=2
    with pytest.raises(ValueError): evaluate(suite)


def test_cli(tmp_path,capsys):
    assert main(['run'])==0
    assert json.loads(capsys.readouterr().out)['passed']==10
    obs=tmp_path/'obs.json'; output=tmp_path/'report.json'
    obs.write_text(json.dumps({c['id']:[] for c in read(STARTER)['cases']}))
    assert main(['run','--observed',str(obs),'-o',str(output)])==1
    assert read(output)['passed']==0
    obs.write_text('{}')
    assert main(['run','--observed',str(obs)])==2
