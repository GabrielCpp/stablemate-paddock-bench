story: none
date: 2026-11-19
elements: CompleteUpload, StartUpload
sources: attachment/service/service.go::Service.CompleteUpload, attachment/store/objects.go::Objects.Size, attachment/store/store.go::Store.MarkUploaded

StartUpload takes a size and refuses one under a byte or over 25 MB, and the attachment shows it until the upload is
completed. The URL it hands out does not hold the uploader to that size. CompleteUpload reads the size of the file the
bucket holds and keeps that one, larger or smaller than declared. A file put at the URL a second time replaces the
first, and a later CompleteUpload keeps the new size.
