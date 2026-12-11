# Outreach emails

Four templates. Short on purpose — long cold emails get deleted. Every one
assumes you have actually looked at the target's API, which is the only reason
any of these work.

**Rules I follow**

- Under 120 words
- One specific observation about their API, not a generic compliment
- One ask, binary, cheap to answer
- No attachments on first contact
- Never claim I have tested something I have not

---

## 1. Cold — startup with a public API

Subject: `one broken error response in your /v1/orders endpoint`

Hi _Lê Ca_,

I was reading through your API docs and noticed the error contract is
inconsistent — `/v1/orders` returns `{"error": {"code": ...}}` but
`/v1/customers` returns a bare string. Typed clients usually break on the
second one after a deploy.

I set up Postman regression suites that catch exactly this class of drift on
every pull request — contracts, filtering, error shapes, wired into CI.

Would a 10-minute screen share be useful to show you what it looks like? If it
is not a fit I will say so and leave you alone.

Lê Ca
_https://github.com/lvcmarch23th_

---

## 2. Cold — agency that builds client APIs

Subject: `QA for the APIs you ship, without hiring`

Hi _Lê Ca_,

You ship client APIs and hand them over. The handover usually ends with "we
tested it manually" because a proper suite is not in scope.

I build the suite as a deliverable: Postman collection under CI, test plan, and
an HTML report the client can run themselves. Two weeks, fixed price, and it
becomes part of what you hand over.

Your clients get a better handover, you get a line item, and nobody has to hire
a QA engineer.

Want me to send a sample report and the two-week plan?

Lê Ca

---

## 3. Warm — after someone complains publicly

Subject: `re: your tweet about the API breaking again`

Hi _Lê Ca_,

Saw your post about the endpoint that broke twice this month. That is almost
always a contract change nobody asserted.

I do one thing: Postman regression suites wired into CI, so the build goes red
before the app does. Demo repo with a working suite and report:
https://github.com/lvcmarch23th/api-testing-service

Happy to walk through it in 10 minutes. No pitch beyond that.

Lê Ca

---

## 4. Follow-up (day 4, one only)

Subject: `closing the loop on API testing`

Hi _Lê Ca_,

Not chasing — just closing this out. If the suite idea is not a priority right
now, that is a perfectly good answer and I will stop here.

If it becomes one, the sample report is here:
https://github.com/lvcmarch23th/api-testing-service/blob/main/docs/sample-report.md

Lê Ca

---

## 5. Vietnamese — local agency / product team

Tiêu đề: `Bộ test API chạy trên CI, bàn giao trong 2 tuần`

Chào anh/chị _Lê Ca_,

Em thấy bên mình dùng _[framework]_ cho API. Vấn đề thường gặp là sau mỗi lần
deploy không có gì chứng minh API vẫn đúng hợp đồng — chỉ có test tay.

Em dựng bộ Postman regression suite chạy trên GitHub Actions: kiểm tra contract,
filter, vòng đời ghi, và định dạng lỗi. Có test plan và báo cáo HTML để team tự
chạy lại.

2 tuần, giá cố định, code nằm trong repo của mình. Anh/chị có muốn em gửi báo
cáo mẫu để xem trước không ạ?

_Lê Ca_
_https://github.com/lvcmarch23th_

---

## Notes on sending

- Send from your own domain, not Gmail, once you can afford the 200k/year.
- Plain text. No images, no tracking pixels, no "book a demo" calendar link on
  first contact.
- One follow-up maximum. Two is spam.
- Track replies, not opens.

## Do not do

- Do not claim you found a vulnerability when you found a style inconsistency.
- Do not attach the full report to a cold email.
- Do not say "I hope this email finds you well."
- Do not write to `support@` — it goes nowhere.
