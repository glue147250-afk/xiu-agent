tell application "Notes"
    set iCloudAcc to account "iCloud"
    set today to current date
    set output to ""
    set myCount to 0
    set allNotes to every note of iCloudAcc
    repeat with n in allNotes
        if myCount >= 20 then exit repeat
        try
            set noteName to name of n
            set noteBody to body of n
            set noteModDate to modification date of n
            set bodyLen to length of noteBody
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
            if bodyLen < 80 and (noteBody contains "<h1> </h1>" or bodyLen < 20) then
                set action to "刪除（空白）"
            else
                set searchText to noteName & noteBody
                if searchText contains "三芝" or searchText contains "USR" or noteName contains "山芝" then
                    set action to "三芝 USR 計畫"
                else if searchText contains "打工度假" then
                    set action to "美國打工度假"
                else if searchText contains "西班牙留" or searchText contains "交換生" then
                    set action to "西班牙留學"
                else if searchText contains "西班牙文" or searchText contains "Hablar" or searchText contains "transporte" or searchText contains "Ari:" then
                    set action to "西文學習"
                else if searchText contains "志工" or searchText contains "華岡青年" or searchText contains "學伴" then
                    set action to "志工活動"
                else if searchText contains "期中" or searchText contains "期末" or searchText contains "GA4" then
                    set action to "學期執行事項"
                else if searchText contains "任務" or searchText contains "代辦" or searchText contains "需要完成" or searchText contains "本週" or searchText contains "連假" then
                    set action to "日常執行事項"
                else if searchText contains "生日快樂" then
                    set action to "個人紀錄"
                else if noteName contains "美國" then
                    set action to "美國打工度假"
                else
                    set action to "其他"
                end if
            end if
            set output to output & stars & " " & noteName & return & "   -> " & action & return
            set myCount to myCount + 1
        end try
    end repeat
    return output
end tell
