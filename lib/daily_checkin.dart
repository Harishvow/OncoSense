// lib/daily_checkin.dart
import 'package:flutter/material.dart';
import 'api_service.dart';

class DailyCheckinScreen extends StatefulWidget {
  final String patientId;
  DailyCheckinScreen({required this.patientId});

  @override
  _DailyCheckinScreenState createState() => _DailyCheckinScreenState();
}

class _DailyCheckinScreenState extends State<DailyCheckinScreen> {
  int moodScore = 2; // 2 = happy, 1 neutral, 0 sad
  bool exercise = false;
  int sleepHours = 6;
  double painLevel = 0;
  int fatigueLevel = 0;
  bool _loading = false;
  String? _message;
  int alertFlag = 0;
  int risk = 0;

  Widget _emojiButton(String emoji, int val) {
    bool selected = moodScore == val;
    return GestureDetector(
      onTap: () => setState(() => moodScore = val),
      child: Container(
        padding: EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: selected ? Colors.blue[100] : Colors.grey[200],
          borderRadius: BorderRadius.circular(8)
        ),
        child: Text(emoji, style: TextStyle(fontSize: 24)),
      ),
    );
  }

  Future<void> _submit() async {
    setState(() { _loading = true; _message = null; });
    try {
      final data = await ApiService.postCheckin(
        widget.patientId,
        moodScore: moodScore,
        exerciseDone: exercise ? "yes" : "no",
        sleepHours: sleepHours,
        painLevel: painLevel.toInt(),
        fatigueLevel: fatigueLevel,
      );

      setState(() {
        _message = data['message'] ?? "Done";
        risk = data['risk'] ?? 0;
        alertFlag = data['alert_flag'] ?? 0;
      });

      // if critical, show dialog
      if (alertFlag == 2) {
        showDialog(context: context, builder: (_) => AlertDialog(
          title: Text("Emergency Alert"),
          content: Text("We notified your doctor. Please be ready to take a call."),
          actions: [
            TextButton(onPressed: () => Navigator.pop(context), child: Text("OK"))
          ],
        ));
      }
    } catch (e) {
      setState(() { _message = "Error: $e"; });
    } finally {
      setState(() { _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text("Daily Check-in"),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Text("How do you feel today?", style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
            SizedBox(height: 8),
            Row(mainAxisAlignment: MainAxisAlignment.spaceEvenly, children: [
              _emojiButton("🙂", 2),
              _emojiButton("😐", 1),
              _emojiButton("😞", 0),
            ]),
            SizedBox(height: 16),
            Row(children: [
              Text("Did you exercise today?"),
              Spacer(),
              Switch(value: exercise, onChanged: (v) => setState(() => exercise = v))
            ]),
            SizedBox(height: 12),
            Text("Sleep hours: $sleepHours"),
            Slider(
              min: 0, max: 12, divisions: 12, value: sleepHours.toDouble(),
              onChanged: (v) => setState(() => sleepHours = v.toInt())
            ),
            SizedBox(height: 12),
            Text("Pain level: ${painLevel.toInt()}"),
            Slider(
              min: 0, max: 10, divisions: 10, value: painLevel,
              onChanged: (v) => setState(() => painLevel = v)
            ),
            SizedBox(height: 12),
            Text("Fatigue level (0-10): $fatigueLevel"),
            Slider(min:0,max:10,divisions:10,value: fatigueLevel.toDouble(),onChanged:(v)=>setState(()=>fatigueLevel=v.toInt())),
            SizedBox(height: 20),
            _loading ? CircularProgressIndicator() : ElevatedButton(
              onPressed: _submit,
              child: Text("Submit Check-in (30s)")
            ),
            SizedBox(height: 16),
            if (_message != null) Card(
              color: alertFlag==2 ? Colors.red[100] : (alertFlag==1 ? Colors.orange[100] : Colors.green[50]),
              child: Padding(
                padding: const EdgeInsets.all(12.0),
                child: Column(
                  children: [
                    Text(_message!, style: TextStyle(fontSize: 16)),
                    SizedBox(height:6),
                    Text("Risk: $risk%", style: TextStyle(fontSize: 12, color: Colors.grey[700])),
                  ],
                ),
              ),
            )
          ],
        ),
      ),
    );
  }
}
