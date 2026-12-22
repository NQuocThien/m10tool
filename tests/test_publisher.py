"""No account, network, or YouTube mutations."""
import tempfile
import unittest
from unittest.mock import MagicMock
from pathlib import Path
import json

from core import youtube_publisher as api


class TestPublisher(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=api.Jobs(Path(tmp.name)/"queue.db")
        self.folder=Path(tmp.name)
        self.yt=MagicMock()
        self.ch="owner"
        self.vid="abc12345678"
        self.msg="Bạn dùng máy nào?"
        self.status={"privacyStatus":"public","uploadStatus":"processed"}
        self.yt.videos().list().execute.return_value={"items":[
            {"snippet":{"channelId":self.ch},"status":self.status}]}
        self.thread=self.yt.commentThreads.return_value
        self.thread.list.return_value.execute.return_value={"items":[]}
        self.thread.insert.return_value.execute.return_value={"snippet":{"topLevelComment":{"id":"comment"}}}

    def track(self):
        self.db.track(self.yt,self.ch,self.vid,self.msg)
        return self.db.rows(self.ch)[0]

    def test_only_when_public_processed_once(self):
        row=self.track()
        for privacy in ("private","unlisted"):
            self.status["privacyStatus"]=privacy
            self.db.check(self.yt,self.ch,row)
        self.status.update(privacyStatus="public",uploadStatus="uploaded")
        self.db.check(self.yt,self.ch,row)
        self.thread.insert.assert_not_called()
        self.status["uploadStatus"]="processed"
        link=self.db.check(self.yt,self.ch,row)
        self.assertIn("lc=comment",link)
        self.db.check(self.yt,self.ch,row)
        self.thread.insert.assert_called_once()
        with self.assertRaises(ValueError):
            self.track()
        self.assertEqual(self.db.rows(self.ch)[0]["state"],"posted")

    def test_exact_author_and_text(self):
        row=self.track()
        def item(cid,who):
            return {"snippet":{"topLevelComment":{"id":cid,"snippet":{"textOriginal":self.msg,
                        "authorChannelId":{"value":who}}}}}
        self.thread.list.return_value.execute.side_effect=[
            {"items":[item("other","viewer")],"nextPageToken":"p2"},
            {"items":[item("original",self.ch)]}]
        self.assertIn("lc=original",self.db.check(self.yt,self.ch,row))
        self.thread.insert.assert_not_called()

    def test_uncertain_write_does_not_retry(self):
        row=self.track()
        self.thread.insert.return_value.execute.side_effect=TimeoutError
        with self.assertRaises(TimeoutError):
            self.db.check(self.yt,self.ch,row)
        self.db.check(self.yt,self.ch,self.db.rows(self.ch)[0])
        self.thread.insert.assert_called_once()
        self.assertEqual(self.db.rows(self.ch)[0]["state"],"sending")

    def test_pause_blocks_stale_worker(self):
        row=self.track()
        self.db.pause(self.ch,self.vid,True)
        self.db.check(self.yt,self.ch,row)
        self.thread.insert.assert_not_called()
        self.db.pause(self.ch,self.vid,False)
        self.db.check(self.yt,self.ch,row)
        self.thread.insert.assert_called_once()

    def test_wrong_channel_and_kids(self):
        with self.assertRaises(ValueError):
            self.db.track(self.yt,"wrong",self.vid,self.msg)
        row=self.track()
        self.status["madeForKids"]=True
        self.db.check(self.yt,self.ch,row)
        self.thread.insert.assert_not_called()
        self.assertEqual(self.db.rows(self.ch)[0]["state"],"blocked")

    def test_schedule(self):
        meta=api.metadata("Test","D","schedule","2099-03-14 19:30",False,True)
        self.assertEqual(meta["status"]["privacyStatus"],"private")
        self.assertEqual(meta["status"]["publishAt"],"2099-03-14T19:30:00+07:00")
        for args in [("schedule","2020-01-01 13:00",False,False),("public","",None,True),
                     ("public","2099-01-01 10:00",False,True)]:
            with self.assertRaises(ValueError):
                api.metadata("A","",*args)

    def test_resumable_upload_and_duplicate(self):
        p=self.folder/"demo.mp4"
        p.write_bytes(b"test clip")
        meta=api.metadata("Test","","private","",False,False)
        req=self.yt.videos.return_value.insert.return_value
        req.next_chunk.side_effect=[(None,None),(None,{"id":self.vid})]
        self.assertEqual(self.db.upload(self.yt,self.ch,p,meta,self.msg),self.vid)
        self.assertEqual(self.db.rows(self.ch)[0]["state"],"waiting")
        with self.assertRaises(ValueError):
            self.db.upload(self.yt,self.ch,p,meta,self.msg)
        self.yt.videos.return_value.insert.assert_called_once()

    def test_add_comment_after_upload(self):
        p=self.folder/"demo.mp4"
        p.write_bytes(b"test clip")
        meta=api.metadata("Test","","private","",False,False)
        self.yt.videos.return_value.insert.return_value.next_chunk.return_value=(None,{"id":self.vid})
        self.db.upload(self.yt,self.ch,p,meta,"")
        self.db.track(self.yt,self.ch,self.vid,self.msg)
        with self.assertRaises(ValueError):
            self.db.track(self.yt,self.ch,self.vid,"overwrite")
        self.assertEqual([(r["state"],r["message"]) for r in self.db.rows(self.ch)],[("waiting",self.msg)])

    def test_draft_and_urls(self):
        p=self.folder/"shorts_vi"/"final.mp4"
        p.parent.mkdir()
        p.write_bytes(b"test")
        config=[dict(id="demo",yt_titles=["A"],yt_description="B",yt_pinned_comment="C")]
        (self.folder/"shorts_config_vi.json").write_text(json.dumps(config),encoding="utf-8")
        self.assertEqual(api.draft(p),("A","B","C"))
        for url in ("https://youtu.be/","https://youtube.com/shorts/","https://www.youtube.com/watch?v="):
            self.assertEqual(api.video_id(url+self.vid),self.vid)
        with self.assertRaises(ValueError):
            api.video_id("https://example.net/"+self.vid)
