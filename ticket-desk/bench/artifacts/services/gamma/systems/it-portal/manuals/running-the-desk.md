# Running the desk

Keep the devices and articles right, read the reports, and set who does what.

## Use cases

- [U1. Add a device](#u1-add-a-device)
- [U2. Move a device and hand it out](#u2-move-a-device-and-hand-it-out)
- [U3. Repair and retire a device](#u3-repair-and-retire-a-device)
- [U4. Write and publish an article](#u4-write-and-publish-an-article)
- [U5. Read the reports of a period](#u5-read-the-reports-of-a-period)
- [U6. Send a report on a schedule](#u6-send-a-report-on-a-schedule)
- [U7. Create a team](#u7-create-a-team)
- [U8. Set a deadline and check the log](#u8-set-a-deadline-and-check-the-log)
- [U9. Make somebody an agent](#u9-make-somebody-an-agent)
- [U10. Be turned away from the admin pages](#u10-be-turned-away-from-the-admin-pages)

The example: a new laptop with tag `QA-1` arrives. You are signed in as an agent for the first five use cases, as an admin for the next four, and as an agent for the last.

## U1. Add a device

Start: the page **Assets** is open and no device has the tag `QA-1`.

1. Open **Add an asset**, type `QA-1` as tag and `ThinkPad T14` as model, and press **Create asset**. The page of the device opens, **In stock**. ([add_device](../device-record.md#add_device))
2. Go back and add `QA-1` again. The page reads "an asset with tag QA-1 already exists". ([add_device](../device-record.md#add_device))

Result: searching `QA-1` shows one row.

## U2. Move a device and hand it out

Start: the record of the new device, **In stock** with no holder.

1. Type `Desk 4.12` under **Location** and press **Save**. The page reads "Device updated." ([edit_details](../device-record.md#edit_details))
2. Type the login of an agent under **Holder** and press **Assign**. The page reads "Device assigned." ([hand_out](../device-record.md#hand_out))

Result: the record reads **Assigned**, names the holder and shows the location `Desk 4.12`.

## U3. Repair and retire a device

Start: the record of the new device, **Assigned**.

1. Press **Send to repair**. The page reads "Device is in repair." ([repair](../device-record.md#repair))
2. Press **Mark repaired**. The page reads "Device is repaired." and the status is **Assigned** again. ([repair](../device-record.md#repair))
3. Type `Screen broken` under **Reason** and press **Retire**. The page reads "Device retired." ([retire](../device-record.md#retire))

Result: the status reads **Retired**, the holder is nobody and no action is offered.

## U4. Write and publish an article

Start: the page **Knowledge** is open.

1. Press **New article**, type a title and a body, and press **Create draft**. The page shows the draft. ([write_article](../knowledge-base.md#write_article))
2. Type `cable, dock` under **Tags** and press **Save**. The page reads "Article saved." ([write_article](../knowledge-base.md#write_article))
3. Press **Publish**. The page reads "Article published." ([publish](../knowledge-base.md#publish))
4. Press **Archive**. The page reads "Article archived." ([archive](../knowledge-base.md#archive))

Result: the article reads **Archived** and keeps its tags.

## U5. Read the reports of a period

Start: the queue is open and tickets were opened today.

1. Press **Reports**. The page shows **Queue**, **Workload** and **SLA attainment**. ([run](../report.md#run))
2. Choose today as **From** and as **To** and press **Run**. The count includes the tickets opened today. ([run](../report.md#run))
3. Choose 2026-01-01 and 2026-01-31 and press **Run**. The dates stay as chosen. ([run](../report.md#run))

Result: **To** reads 2026-01-31 and the page counts that month only.

## U6. Send a report on a schedule

Start: you are an admin on **Scheduled reports**.

1. Choose queue, type `0 8 * * 1` and your address under **Recipients**, and press **Schedule**. The page reads "Schedule created." ([schedule](../report.md#schedule))
2. Type `99 99 99 99 99` and press **Schedule**. The page refuses it. ([schedule](../report.md#schedule))
3. Under **Send one now**, choose a kind and press **Run**. The page reads "Report sent." ([send_now](../report.md#send_now))
4. Press **Remove** on your row. The page reads "Schedule removed." ([remove_schedule](../report.md#remove_schedule))

Result: the table holds no row for your schedule.

## U7. Create a team

Start: you are an admin on **Teams**.

1. Press **Create team** with no name. The page reads "Name the team." ([create_team](../admin-area.md#create_team))
2. Type `Onboarding`, choose a lead and press **Create team**. The page reads "Team created." ([create_team](../admin-area.md#create_team))
3. Choose **No lead** on the new card and press **Save team**. The page reads "Team saved." ([save_team](../admin-area.md#save_team))

Result: the team **Onboarding** is listed and its lead reads **No lead**.

## U8. Set a deadline and check the log

Start: you are an admin on **SLA policies**.

1. Type 30 as first response and 20 as resolution and press **Save policy**. The page refuses it. ([save_policy](../admin-area.md#save_policy))
2. Type 30 and 240 for a category and priority with no row, and press **Save policy**. The row appears. ([save_policy](../admin-area.md#save_policy))
3. Press **Remove** on that row. The page reads "Policy removed." ([remove_policy](../admin-area.md#remove_policy))
4. Open **Audit log**, type an unknown id under **Object id** and press **Show**. It reads "No events for that object." ([read_log](../admin-area.md#read_log))

Result: the policy table is as before.

## U9. Make somebody an agent

Start: you are an admin on **Users and roles**, and a colleague has the role **Customer**.

1. Choose **Agent** in the row of the colleague and press **Save**. The page reads "Role saved." ([set_role](../admin-area.md#set_role))
2. Ask the colleague to sign in. The page **Queue** opens for them. ([sign_in](../staff-sign-in.md#sign_in))

Result: their row reads **Agent** and they see the queue.

## U10. Be turned away from the admin pages

Start: you are signed in as an agent.

1. Look at the header. There is no **Admin** link. ([refuse](../staff-sign-in.md#refuse))
2. Type the address of the admin pages. The page reads "Your role (agent) cannot open this page." ([refuse](../staff-sign-in.md#refuse))
3. Press **Back**. The queue opens. ([refuse](../staff-sign-in.md#refuse))

Result: you read no setting.
