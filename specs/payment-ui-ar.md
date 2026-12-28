# Arabic interface text for Spec 001

This is supporting content for [Spec 001](001-payment-follow-up.md). The application is Arabic and right-to-left. The following validation and confirmation texts are proposals for review; the WhatsApp template was provided by the project owner. These texts do not add new business rules.

## WhatsApp message

> مرحبًا {client_name}، كيف حالك؟ بتمنى تكون بخير 🌷
> حبيت أتواصل معك بخصوص دفعة مشروع {project_name} بقيمة {amount} شيكل، واللي كان موعدها المتفق عليه بتاريخ {due_date}.
> شكرًا لتعاونك، ويعطيك العافية.

Replace the placeholders with the saved values; show the due date as day/month/year, for example `5/1/2027`. The user can edit or erase the text in WhatsApp before sending it.

## Status labels

| Status | Arabic |
| --- | --- |
| Pending | قيد الانتظار |
| Due today | مستحقة اليوم |
| Overdue | متأخرة |
| Paid | مدفوعة |

## Proposed messages

| Situation | Arabic text |
| --- | --- |
| Invalid client name | أدخلي اسم العميل، بحد أقصى 100 حرف. |
| Invalid project name | أدخلي اسم المشروع، بحد أقصى 100 حرف. |
| Invalid WhatsApp format | أدخلي رقم واتساب صحيحًا مع رمز الدولة. |
| Invalid amount | أدخلي مبلغًا صحيحًا من 1 إلى 999,999,999 شيكل، بدون كسور. |
| Payment total exceeds project price | مجموع الدفعات لا يمكن أن يتجاوز سعر المشروع. |
| Invalid due date | أدخلي موعد دفع صحيحًا. |
| Invalid actual payment date | أدخلي تاريخ دفع صحيحًا لا يقع في المستقبل. |
| Recently followed up | تابعتِ هذه الدفعة مؤخرًا. تقدري تسجّلي متابعة جديدة بعد {next_follow_up_time}. |
| Undo paid | هل أنتِ متأكدة إنك بدك ترجّعي الدفعة إلى غير مدفوعة؟ سيتم مسح تاريخ الدفع الفعلي المسجّل. |
| Delete unpaid payment | هل أنتِ متأكدة إنك بدك تحذفي هذه الدفعة؟ سيتم حذف بياناتها ومتابعاتها. |
| Change project price | هل أنتِ متأكدة إنك بدك تعدّلي سعر المشروع؟ |
| Change unpaid payment amount | هل أنتِ متأكدة إنك بدك تعدّلي مبلغ الدفعة؟ |

Confirmations offer **تأكيد** and **إلغاء**. Undoing a paid status and deleting the payment are separate actions.
