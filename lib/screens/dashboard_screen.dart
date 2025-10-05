// lib/screens/dashboard_screen.dart

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:fl_chart/fl_chart.dart';
import '../providers/patient_provider.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<PatientProvider>(
      builder: (context, provider, child) {
        if (provider.isLoading) {
          return const Center(child: CircularProgressIndicator());
        }

        final dashboard = provider.dashboardData;
        if (dashboard == null) {
          return Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Text('Unable to load dashboard'),
                const SizedBox(height: 16),
                ElevatedButton(
                  onPressed: () => provider.loadDashboard(),
                  child: const Text('Retry'),
                ),
              ],
            ),
          );
        }

        final patient = dashboard.patient;
        final lastCheckin = dashboard.lastCheckin;
        final aiRisk = dashboard.aiRisk;

        return RefreshIndicator(
          onRefresh: () => provider.loadDashboard(),
          child: SingleChildScrollView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildPatientCard(patient),
                const SizedBox(height: 16),
                _buildRiskCard(aiRisk, lastCheckin),
                const SizedBox(height: 16),
                if (lastCheckin != null) _buildLastCheckinCard(lastCheckin),
                const SizedBox(height: 16),
                if (dashboard.recentCheckins.isNotEmpty)
                  _buildRiskTrendChart(dashboard.recentCheckins),
                const SizedBox(height: 16),
                _buildQuickActions(context),
              ],
            ),
          ),
        );
      },
    );
  }

  // -------------------- Patient Info Card --------------------
  Widget _buildPatientCard(patient) {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                CircleAvatar(
                  radius: 30,
                  backgroundColor: const Color(0xFF667EEA),
                  child: Text(
                    patient.name[0].toUpperCase(),
                    style: const TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                    ),
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(patient.name,
                          style: const TextStyle(
                              fontSize: 20, fontWeight: FontWeight.bold)),
                      Text('ID: ${patient.patientId}',
                          style: const TextStyle(color: Colors.grey)),
                    ],
                  ),
                ),
              ],
            ),
            const Divider(height: 24),
            _buildInfoRow(Icons.person, '${patient.gender}, ${patient.age} years'),
            _buildInfoRow(Icons.local_hospital, patient.cancerType),
            _buildInfoRow(Icons.medical_services, 'Stage: ${patient.cancerStage}'),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(IconData icon, String text) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Icon(icon, size: 20, color: const Color(0xFF667EEA)),
          const SizedBox(width: 8),
          Text(text, style: const TextStyle(fontSize: 14)),
        ],
      ),
    );
  }

  // -------------------- AI Risk Card --------------------
  Widget _buildRiskCard(aiRisk, lastCheckin) {
    Color riskColor;
    IconData riskIcon;

    switch (aiRisk.riskLevel.toLowerCase()) {
      case 'high':
      case 'critical':
        riskColor = Colors.red;
        riskIcon = Icons.warning;
        break;
      case 'medium':
      case 'moderate':
        riskColor = Colors.orange;
        riskIcon = Icons.info;
        break;
      default:
        riskColor = Colors.green;
        riskIcon = Icons.check_circle;
    }

    final riskScore = lastCheckin?.riskScore ?? 0;

    // ✅ Added: AI Assistant message (from backend)
    final aiMessage = aiRisk.message ?? "You're doing well today!";

    return Card(
      elevation: 4,
      color: riskColor.withOpacity(0.1),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(riskIcon, color: riskColor, size: 32),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('AI Risk Level: ${aiRisk.riskLevel}',
                          style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                              color: riskColor)),
                      Text('Score: $riskScore/100',
                          style: TextStyle(color: riskColor)),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Text(aiRisk.reason, style: const TextStyle(fontSize: 14)),
            const SizedBox(height: 12),

            // 🧠 AI Assistant Message
            Container(
              decoration: BoxDecoration(
                color: Colors.teal.withOpacity(0.1),
                borderRadius: BorderRadius.circular(10),
              ),
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  const Icon(Icons.smart_toy, color: Colors.teal),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      aiMessage,
                      style: const TextStyle(
                        fontStyle: FontStyle.italic,
                        fontSize: 14,
                        color: Colors.black87,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  // -------------------- Last Check-in Card --------------------
  Widget _buildLastCheckinCard(checkin) {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Last Check-in',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildSymptomIndicator('Pain', checkin.painLevel ?? 0, Icons.flash_on),
                _buildSymptomIndicator('Fatigue', checkin.fatigueLevel ?? 0, Icons.battery_alert),
                _buildSymptomIndicator('Sleep', checkin.sleepHours ?? 0, Icons.bedtime, max: 12),
              ],
            ),
            const SizedBox(height: 12),
            if (checkin.headacheLevel != null && checkin.headacheLevel > 0)
              _buildInfoRow(Icons.headset, 'Headache: ${checkin.headacheLevel}/10'),
            if (checkin.visionIssue == 'yes')
              _buildInfoRow(Icons.remove_red_eye, 'Vision issues reported'),
            if (checkin.dizziness == 'yes')
              _buildInfoRow(Icons.rotate_right, 'Dizziness reported'),
          ],
        ),
      ),
    );
  }

  Widget _buildSymptomIndicator(String label, int value, IconData icon, {int max = 10}) {
    return Column(
      children: [
        Icon(icon, size: 30, color: const Color(0xFF667EEA)),
        const SizedBox(height: 4),
        Text(label, style: const TextStyle(fontSize: 12, color: Colors.grey)),
        Text('$value/$max',
            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
      ],
    );
  }

  // -------------------- Risk Trend Chart --------------------
  Widget _buildRiskTrendChart(List recentCheckins) {
    final spots = recentCheckins
        .asMap()
        .entries
        .map<FlSpot>((entry) =>
            FlSpot(entry.key.toDouble(), (entry.value.riskScore ?? 0).toDouble()))
        .toList();

    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Risk Trend (Last 7 Days)',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 20),
            SizedBox(
              height: 200,
              child: LineChart(
                LineChartData(
                  gridData: FlGridData(show: true, drawVerticalLine: false),
                  titlesData: FlTitlesData(
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 40,
                        getTitlesWidget: (value, meta) =>
                            Text(value.toInt().toString(),
                                style: const TextStyle(fontSize: 12)),
                      ),
                    ),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (value, meta) {
                          if (value.toInt() < recentCheckins.length) {
                            return Text('Day ${value.toInt() + 1}',
                                style: const TextStyle(fontSize: 10));
                          }
                          return const Text('');
                        },
                      ),
                    ),
                    rightTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    topTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
                  ),
                  borderData: FlBorderData(show: false),
                  minX: 0,
                  maxX: (spots.length - 1).toDouble(),
                  minY: 0,
                  maxY: 100,
                  lineBarsData: [
                    LineChartBarData(
                      spots: spots,
                      isCurved: true,
                      color: const Color(0xFF667EEA),
                      barWidth: 3,
                      dotData: FlDotData(show: true),
                      belowBarData: BarAreaData(
                        show: true,
                        color: const Color(0xFF667EEA).withOpacity(0.2),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // -------------------- Quick Actions --------------------
  Widget _buildQuickActions(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Quick Actions',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildActionButton(context, 'Daily Check-in', Icons.favorite, Colors.red,
                  () => DefaultTabController.of(context).animateTo(1)),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildActionButton(
                  context,
                  'Upload Records',
                  Icons.upload_file,
                  Colors.blue,
                  () => DefaultTabController.of(context).animateTo(2)),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildActionButton(BuildContext context, String label, IconData icon,
      Color color, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: color.withOpacity(0.3)),
        ),
        child: Column(
          children: [
            Icon(icon, size: 32, color: color),
            const SizedBox(height: 8),
            Text(label,
                textAlign: TextAlign.center,
                style: TextStyle(
                    fontSize: 12, fontWeight: FontWeight.w600, color: color)),
          ],
        ),
      ),
    );
  }
}
