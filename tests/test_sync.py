import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('sync',ROOT/'scripts/sync.py')
sync=importlib.util.module_from_spec(spec);spec.loader.exec_module(sync)
INDEX=(ROOT/'index.html').read_text()
RESUME=(ROOT/'resume.html').read_text()

class SyncTests(unittest.TestCase):
    def test_github_new_repo_and_updated_stars(self):
        def repo(name,stars,private=False):
            return {'name':name,'private':private,'owner':{'login':sync.USER},'language':'Dart','description':'<safe>','stargazers_count':stars,'forks_count':2}
        with patch.object(sync,'github_repos',return_value=[repo('new-flutter-app',7),repo('Meal-management',22),repo('private-test',1,True)]):
            i,r=sync.sync_github(INDEX,RESUME)
        self.assertIn('new-flutter-app',i); self.assertIn('★ 22',i)
        self.assertIn('Forks 2',i);self.assertIn('Showing 2 of 2 repositories',i)
        self.assertNotIn('private-test',i);self.assertIn('&lt;safe&gt;',i)
        self.assertIn('All <!--SYNC:REPO_COUNT-->2',r)
        self.assertEqual(sync.replace(i,'REPO_COUNT','2'),i)
    def test_orcid_deduplicates_manual_doi(self):
        work=lambda title,doi:{'title':title,'doi':doi,'year':'2027','kind':'Journal Article','url':'https://doi.org/'+doi,'venue':'Example'}
        with patch.object(sync,'orcid_works',return_value=[work('Duplicate','10.1109/compas72317.2026.11834184'),work('New research','10.1234/new')]):
            i,r=sync.sync_orcid(INDEX,RESUME)
        self.assertNotIn('Duplicate',i);self.assertEqual(i.count('New research'),1)
        self.assertIn('<strong>6</strong><span>Research works',i);self.assertIn('New research',r)
        with patch.object(sync,'orcid_works',return_value=[work('New research','10.1234/new')]):
            ii,rr=sync.sync_orcid(i,r)
        self.assertEqual(ii,i);self.assertEqual(rr,r)
    def test_codeforces_keeps_combined_count(self):
        with patch.object(sync,'codeforces_stats',return_value=(875,1000,1224,'pupil')):
            i,r=sync.sync_codeforces(INDEX,RESUME)
        self.assertIn('875 unique problems solved',i);self.assertIn('900+',i)
        self.assertIn('900+',r);self.assertIn('current rating 1000',r)
    def test_failure_preserves_snapshot(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/'index.html').write_text(INDEX);(root/'resume.html').write_text(RESUME)
            with patch.object(sync,'ROOT',root),patch.object(sync,'sync_github',side_effect=ValueError),patch.object(sync,'sync_orcid',side_effect=ValueError),patch.object(sync,'sync_codeforces',side_effect=ValueError):
                sync.main()
            self.assertEqual((root/'index.html').read_text(),INDEX)
            self.assertEqual((root/'resume.html').read_text(),RESUME)
if __name__=='__main__': unittest.main()
