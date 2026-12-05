import pytest
from common import destination

def test_no_overwrite(tmp_path):
    p=tmp_path/"existing";p.write_text("x")
    with pytest.raises(ValueError):destination(str(p))

def test_compare():
    from engine import compare
    a=[{"path":"a","size":2,"hashes":{"MD5":"x"}},{"path":"b","size":3,"hashes":{}}]
    b=[{"path":"a","size":2,"hashes":{"MD5":"x"}},{"path":"b","size":3,"hashes":{}}]
    assert [r["status"] for r in compare(a,b)]==["hash_match","same_size_unverified"]
