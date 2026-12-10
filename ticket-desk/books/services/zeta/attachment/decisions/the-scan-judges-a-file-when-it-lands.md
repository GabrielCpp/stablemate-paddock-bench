story: none
date: 2026-11-19
elements: TheFileArrives, CompleteUpload, GetDownloadUrl, AttachmentRecord
sources: attachment/handlers/scan.go::Scan.Handle, attachment/service/service.go::Service.Scan, attachment/domain/attachment.go::Verdict

The scan does not wait for the uploader to complete. The attachments bucket announces every file put at an upload URL
on the bus, and the scan handler hears that announcement as it hears the service's own. It judges a pending attachment
at once, by its file name and its content type, and never by the bytes. So an attachment whose file has arrived
already carries its verdict while it is still not uploaded, and completing it later only marks it uploaded.

CompleteUpload announces the file a second time. The scan finds the attachment already judged and leaves it as it is,
so completing twice changes nothing a caller sees.

GetDownloadUrl has a refusal for an uploaded file still being scanned. The book states no rule for it: no call of the
service completes an upload whose file is not in the bucket, and the bucket's announcement reaches the scan before
any caller can complete. A stack whose bucket announced nothing would show it, and this one does.
