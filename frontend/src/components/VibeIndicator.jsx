import React from 'react';
import { Smile, Meh, Frown } from 'lucide-react';

function VibeIndicator({ vibe }) {
  const getVibeIcon = () => {
    switch (vibe) {
      case 'thriving':
        return <Smile size={20} color="#8BAE66" />;
      case 'stable':
        return <Meh size={20} color="#EBD5AB" />;
      case 'stressed':
        return <Frown size={20} color="#d9534f" />;
      default:
        return <Meh size={20} color="#EBD5AB" />;
    }
  };

  const getVibeColor = () => {
    switch (vibe) {
      case 'thriving':
        return '#8BAE66';
      case 'stable':
        return '#EBD5AB';
      case 'stressed':
        return '#d9534f';
      default:
        return '#EBD5AB';
    }
  };

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
      {getVibeIcon()}
      <span style={{ color: getVibeColor(), fontWeight: 'bold', textTransform: 'capitalize' }}>
        {vibe.replace('_', ' ')}
      </span>
    </div>
  );
}

export default VibeIndicator;
