import React, { useState } from "react";
import { Button, Image, StyleSheet, Text, View } from "react-native";
import * as ImagePicker from "expo-image-picker";
import * as Location from "expo-location";

import { HelloWave } from "@/components/HelloWave";
import ParallaxScrollView from "@/components/ParallaxScrollView";
import { ThemedText } from "@/components/ThemedText";
import { ThemedView } from "@/components/ThemedView";

export default function HomeScreen() {
  const [imageUri, setImageUri] = useState(null);
  const [location, setLocation] = useState(null);
  const [timestamp, setTimestamp] = useState(null);

  const captureImageWithLocation = async () => {
    const cameraPermission = await ImagePicker.requestCameraPermissionsAsync();
    if (cameraPermission.status !== "granted") {
      alert("Camera permission is required to capture images.");
      return;
    }

    const locationPermission =
      await Location.requestForegroundPermissionsAsync();
    if (locationPermission.status !== "granted") {
      alert("Location permission is required to fetch the location.");
      return;
    }

    const result = await ImagePicker.launchCameraAsync();
    if (!result.canceled) {
      setImageUri(result.assets[0].uri);

      // Format timestamp
      const formattedTimestamp = new Date().toLocaleString();
      setTimestamp(formattedTimestamp);

      // Get current location
      const userLocation = await Location.getCurrentPositionAsync({});
      setLocation(userLocation.coords);
      console.log("Location:", userLocation.coords);
    }
  };

  const sendToBackend = () => {
    if (imageUri && location && timestamp) {
      console.log("Sending to backend:", {
        imageUri,
        timestamp,
        location,
      });
      alert("Image and data sent to the backend!");
    } else {
      alert("Capture an image with location and timestamp first.");
    }
  };

  return (
    <ParallaxScrollView
      headerBackgroundColor={{ light: "#A1CEDC", dark: "#1D3D47" }}
      headerImage={
        <Image
          source={require("@/assets/images/nitrr.png")}
          style={styles.reactLogo}
        />
      }
    >
      <ThemedView style={styles.titleContainer}>
        <ThemedText type="title">Billboard Detection!</ThemedText>
      </ThemedView>

      <ThemedView style={styles.stepContainer}>
        <Button
          title="Capture Image with Location"
          onPress={captureImageWithLocation}
        />
        {imageUri && (
          <View style={styles.previewContainer}>
            <Image source={{ uri: imageUri }} style={styles.previewImage} />
            <View>
              {location && timestamp ? (
                <>
                  <ThemedText>Latitude: {location.latitude}</ThemedText>
                  <ThemedText>Longitude: {location.longitude}</ThemedText>
                  <ThemedText>Timestamp: {timestamp}</ThemedText>
                </>
              ) : (
                <Text>Fetching location and timestamp...</Text>
              )}
            </View>
            <Button title="Send to Backend" onPress={sendToBackend} />
          </View>
        )}
      </ThemedView>
    </ParallaxScrollView>
  );
}

const styles = StyleSheet.create({
  titleContainer: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
  },
  stepContainer: {
    gap: 8,
    marginBottom: 8,
  },
  previewContainer: {
    alignItems: "center",
    marginTop: 16,
    gap: 16,
  },
  previewImage: {
    width: 200,
    height: 200,
    marginBottom: 8,
  },
  reactLogo: {
    height: 278,
    width: 490,
    bottom: 0,
    left: 0,
    position: "absolute",
  },
});
