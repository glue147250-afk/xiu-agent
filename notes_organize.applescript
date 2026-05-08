tell application "Notes"
    set iCloudAcc to account "iCloud"
    set today to current date
    set processedCount to 0
    set deletedCount to 0
    set starsCount to 0

    -- PASS 1: 分類 + 移動 + 刪除空白（只處理 Notes 和 Quick Notes 資料夾）
    set catchAllFolders to {"Notes", "Quick Notes"}
    repeat with folderName in catchAllFolders
        try
            set folderNotes to every note of folder (folderName as string) of iCloudAcc
            repeat with n in folderNotes
                try
                    set noteName to name of n
                    set noteBody to body of n
                    set noteModDate to modification date of n
                    set bodyLen to length of noteBody

                    -- 空白判斷：body 很短且只有標題殼
                    if bodyLen < 80 and (noteBody contains "<h1> </h1>" or bodyLen < 20) then
                        delete n
                        set deletedCount to deletedCount + 1
                    else
                        -- 計算星星
                        set secDiff to (today - noteModDate) as integer
                        set daysDiff to secDiff / 86400
                        if daysDiff <= 7 then
                            set stars to "★★★★★"
                        else if daysDiff <= 30 then
                            set stars to "★★★★"
                        else if daysDiff <= 90 then
                            set stars to "★★★"
                        else if daysDiff <= 180 then
                            set stars to "★★"
                        else
                            set stars to "★"
                        end if

                        -- 加星星到標題
                        if not (noteName starts with "★") then
                            set newName to stars & " " & noteName
                            set name of n to newName
                            set noteName to newName
                        end if

                        -- ===== 標題優先分類 =====
                        if noteName contains "三芝" or noteName contains "USR" or noteName contains "山芝" or noteName contains "地方創生" then
                            set targetFolder to "三芝 USR 計畫"
                        else if noteName contains "打工度假" or noteName contains "美簽" then
                            set targetFolder to "美國打工度假"
                        else if noteName contains "西班牙留" or noteName contains "交換生" then
                            set targetFolder to "西班牙留學"
                        else if noteName contains "西班牙文" or noteName contains "西文" or noteName contains "español" then
                            set targetFolder to "西文學習"
                        else if noteName contains "志工" or noteName contains "華岡" or noteName contains "學伴" then
                            set targetFolder to "志工活動"
                        else if noteName contains "作業" or noteName contains "期中" or noteName contains "期末" or noteName contains "考試" or noteName contains "GA4" or noteName contains "報告" then
                            set targetFolder to "學期執行事項"
                        else if noteName contains "任務" or noteName contains "代辦" or noteName contains "需要完成" or noteName contains "本週" or noteName contains "連假" then
                            set targetFolder to "日常執行事項"
                        else if noteName contains "生日快樂" or noteName contains "日記" then
                            set targetFolder to "個人紀錄"
                        -- ===== 內文備援分類 =====
                        else if noteBody contains "三芝" then
                            set targetFolder to "三芝 USR 計畫"
                        else if noteBody contains "打工度假" or (noteBody contains "美國" and noteBody contains "打工") then
                            set targetFolder to "美國打工度假"
                        else if noteBody contains "西班牙留" or noteBody contains "交換生" then
                            set targetFolder to "西班牙留學"
                        else if noteBody contains "Hablar" or noteBody contains "transporte" or noteBody contains "español" then
                            set targetFolder to "西文學習"
                        else if noteBody contains "華岡青年" or noteBody contains "學伴計劃" then
                            set targetFolder to "志工活動"
                        else if noteBody contains "期中" or noteBody contains "期末" then
                            set targetFolder to "學期執行事項"
                        else
                            set targetFolder to "其他"
                        end if

                        move n to folder targetFolder of iCloudAcc
                        set processedCount to processedCount + 1
                    end if
                end try
            end repeat
        end try
    end repeat

    -- PASS 2: 幫其他資料夾的現有備忘錄也加上星星（不移動）
    set existingFolders to {"English Reading", "三芝 USR 計畫", "作文1", "作文2", "個人紀錄", "其他", "單字", "學期執行事項", "志工活動", "旅遊", "日常執行事項", "美國打工度假", "義賣", "西文學習", "西班牙留學", "雅思"}
    repeat with folderName in existingFolders
        try
            set folderNotes to every note of folder (folderName as string) of iCloudAcc
            repeat with n in folderNotes
                try
                    set noteName to name of n
                    if not (noteName starts with "★") then
                        set noteModDate to modification date of n
                        set secDiff to (today - noteModDate) as integer
                        set daysDiff to secDiff / 86400
                        if daysDiff <= 7 then
                            set stars to "★★★★★"
                        else if daysDiff <= 30 then
                            set stars to "★★★★"
                        else if daysDiff <= 90 then
                            set stars to "★★★"
                        else if daysDiff <= 180 then
                            set stars to "★★"
                        else
                            set stars to "★"
                        end if
                        set name of n to stars & " " & noteName
                        set starsCount to starsCount + 1
                    end if
                end try
            end repeat
        end try
    end repeat

    return "完成！" & return & "分類移動：" & processedCount & " 篇" & return & "刪除空白：" & deletedCount & " 篇" & return & "其他資料夾加星星：" & starsCount & " 篇"
end tell
