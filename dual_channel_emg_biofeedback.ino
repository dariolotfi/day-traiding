/*
 * Dual-Channel Surface EMG Biofeedback System
 * Reads from two EMG sensors, triggers LED feedback, 
 * and outputs data for the Arduino Serial Plotter.
 */

// --- Pin Definitions ---
const int flexorPin = A0;      // EMG Sensor 1 (Forearm Flexor)
const int extensorPin = A1;    // EMG Sensor 2 (Forearm Extensor)
const int flexorLED = 2;       // LED for Flexor feedback
const int extensorLED = 3;     // LED for Extensor feedback

// --- Calibration Variables ---
// Adjust this threshold based on your resting vs. active readings.
// It should be higher than the resting noise, but lower than a full contraction.
const int activationThreshold = 300; 

void setup() {
  // Initialize serial communication at a high baud rate for smooth plotting
  Serial.begin(115200);

  // Set the LED pins as outputs
  pinMode(flexorLED, OUTPUT);
  pinMode(extensorLED, OUTPUT);

  // Optional: Quick blink to show the system has started successfully
  digitalWrite(flexorLED, HIGH);
  digitalWrite(extensorLED, HIGH);
  delay(500);
  digitalWrite(flexorLED, LOW);
  digitalWrite(extensorLED, LOW);
}

void loop() {
  // 1. Read the raw analog values from both EMG sensors
  int flexorValue = analogRead(flexorPin);
  int extensorValue = analogRead(extensorPin);

  // 2. Process Biofeedback for Sensor 1 (Flexor)
  if (flexorValue > activationThreshold) {
    digitalWrite(flexorLED, HIGH); // Muscle is active, turn LED ON
  } else {
    digitalWrite(flexorLED, LOW);  // Muscle is resting, turn LED OFF
  }

  // 3. Process Biofeedback for Sensor 2 (Extensor)
  if (extensorValue > activationThreshold) {
    digitalWrite(extensorLED, HIGH); // Muscle is active, turn LED ON
  } else {
    digitalWrite(extensorLED, LOW);  // Muscle is resting, turn LED OFF
  }

  // 4. Send Data to Serial Plotter
  // Format: "Label:Value,Label:Value"
  Serial.print("Flexor:");
  Serial.print(flexorValue);
  Serial.print(",");
  
  Serial.print("Extensor:");
  Serial.print(extensorValue);
  Serial.print(",");
  
  // Plot the threshold line as a visual reference
  Serial.print("Threshold:");
  Serial.println(activationThreshold);

  // 5. Small delay to stabilize the sampling rate (~100 samples per second)
  delay(10);
}